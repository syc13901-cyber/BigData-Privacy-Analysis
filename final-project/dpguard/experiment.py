# -*- coding: utf-8 -*-
"""实验流程：训练目标模型（非私有 / 早停 / DP-SGD），执行成员推断攻击并汇总结果"""
import csv
import json
import os

import numpy as np

from .attack import evaluate_attacks, fit_attacks
from .data import load_mnist, make_datasets
from .model import MLP, train
from .privacy import compute_epsilon, find_noise_multiplier

HIDDEN = 128             # 隐藏层单元数
DELTA = 1e-5             # 差分隐私参数 δ
N_TARGET = 4000          # 目标模型训练集规模（同时作为攻击评估中的成员数量）
LOT = 250                # DP-SGD 期望批大小：采样率 q = 250 / 4000 = 0.0625
EPOCHS_DP = 40           # DP 训练轮数：40 × 4000 / 250 = 640 步
BASE = dict(epochs=60, lr=0.1, batch=128)       # 非私有模型的训练配置
# 各隐私预算下由独立验证集网格搜索确定的 DP-SGD 超参数（裁剪阈值 C、学习率）
# 搜索范围 C∈{2,4,8}、lr∈{0.25,0.5,1.0}，五个预算下均选中 C=2、lr=0.25
DP_PARAMS = {
    8.0: dict(clip=2.0, lr=0.25),
    4.0: dict(clip=2.0, lr=0.25),
    2.0: dict(clip=2.0, lr=0.25),
    1.0: dict(clip=2.0, lr=0.25),
    0.5: dict(clip=2.0, lr=0.25),
}
EPS_LIST = (8.0, 4.0, 2.0, 1.0, 0.5)
KINDS = ('plain', 'early', 'dp')


def load_data(data_dir, n=N_TARGET):
    """读取 MNIST 并完成数据划分，返回 (data, test)。
    成员/非成员、影子训练/影子留出各取 n 个样本，保证攻击评估的两类样本均衡。"""
    x_train, y_train, x_test, y_test = load_mnist(data_dir)
    data = make_datasets(x_train, y_train, n_target=n, n_target_out=n,
                         n_shadow_train=n, n_shadow_out=n, n_val=4000)
    return data, (x_test, y_test)


def dp_budget(n, eps, epochs=EPOCHS_DP, lot=LOT, delta=DELTA):
    """由目标隐私预算 ε 反解噪声乘子 σ，并核算实际的 (ε, α)"""
    q, steps = lot / n, int(round(epochs * n / lot))
    sigma = find_noise_multiplier(q, steps, eps, delta)
    eps_actual, alpha = compute_epsilon(q, sigma, steps, delta)
    return dict(sigma=sigma, eps=eps_actual, alpha=alpha, q=q, steps=steps)


def make_train_fn(kind, sigma=0.0, clip=4.0, lr=None, hidden=HIDDEN,
                  epochs=None, batch=None, on_epoch=None):
    """
    构造一个"训练算法" train_fn(x, y, seed) -> model。
    影子模型与目标模型调用同一个函数，保证两者的训练行为一致。
    on_epoch 用于把每轮训练进度回传给图形界面；hidden/epochs/batch 允许界面覆盖默认配置。
    """
    if kind == 'dp':
        lr = 0.5 if lr is None else lr
        ep = EPOCHS_DP if epochs is None else epochs
        b = LOT if batch is None else batch

        def fn(x, y, seed):
            model = MLP(n_in=x.shape[1], hidden=hidden, seed=seed)
            model.history = train(model, x, y, ep, lr, batch=b, clip=clip,
                                  noise=sigma, seed=seed, on_epoch=on_epoch)
            return model
    else:
        lr = BASE['lr'] if lr is None else lr
        ep = BASE['epochs'] if epochs is None else epochs
        b = BASE['batch'] if batch is None else batch

        def fn(x, y, seed):
            model = MLP(n_in=x.shape[1], hidden=hidden, seed=seed)
            if kind == 'early':                  # 留出 10% 作验证集，用于早停
                n_val = len(y) // 10
                model.history = train(model, x[n_val:], y[n_val:], ep, lr,
                                      b, seed=seed, val=(x[:n_val], y[:n_val]),
                                      patience=3, on_epoch=on_epoch)
            else:
                model.history = train(model, x, y, ep, lr, b,
                                      seed=seed, on_epoch=on_epoch)
            return model
    return fn


def score_membership(attacks, model, x_mem, y_mem, x_non, y_non):
    """返回各攻击在目标模型上的成员/非成员得分，供 ROC 曲线与得分分布图使用"""
    p_mem, p_non = model.predict(x_mem), model.predict(x_non)
    return {name: (a.score(p_mem, y_mem), a.score(p_non, y_non)) for name, a in attacks.items()}


def run_one(kind, data, test, eps=None, seed=0, dp_params=None, hidden=HIDDEN,
            epochs=None, batch=None,
            progress=None, on_epoch=None, on_shadow=None, return_model=False):
    """
    训练一个目标模型及其影子模型，评估分类精度与成员推断攻击效果。
    progress(msg) 报告当前阶段，on_epoch(rec) 报告目标模型的逐轮指标，
    on_shadow(k) 报告第 k 个影子模型开始训练。
    """
    budget = None
    params = dict(DP_PARAMS.get(eps, {}))
    params.update(dp_params or {})
    if kind == 'dp':
        ep = EPOCHS_DP if epochs is None else epochs
        b = LOT if batch is None else batch
        budget = dp_budget(len(data['target_train'][1]), eps, epochs=ep, lot=b)
        fn = make_train_fn(kind, sigma=budget['sigma'], hidden=hidden, epochs=epochs,
                           batch=batch, on_epoch=on_epoch, **params)
    else:
        fn = make_train_fn(kind, hidden=hidden, epochs=epochs, batch=batch,
                           on_epoch=on_epoch)

    x, y = data['target_train']
    if progress:
        progress('训练目标模型')
    target = fn(x, y, seed)                       # 目标模型
    if kind == 'early':                           # 验证集样本未参与梯度更新，不计入成员
        x_mem, y_mem = x[len(y) // 10:], y[len(y) // 10:]
    else:
        x_mem, y_mem = x, y
    x_non, y_non = data['target_out']
    x_non, y_non = x_non[:len(x_mem)], y_non[:len(x_mem)]

    if progress:
        progress('训练影子模型并拟合攻击')
    attacks = fit_attacks(fn, data, seed, on_shadow=on_shadow)   # 用相同算法训练影子模型
    result = evaluate_attacks(attacks, target, x_mem, y_mem, x_non, y_non)
    out = {'kind': kind, 'eps': budget['eps'] if budget else None,
           'sigma': budget['sigma'] if budget else None,
           'alpha': budget['alpha'] if budget else None,
           'params': params if kind == 'dp' else BASE,
           'history': getattr(target, 'history', []),
           'train_acc': target.accuracy(x_mem, y_mem),
           'test_acc': target.accuracy(*test), 'attacks': result}
    if return_model:
        out['model'] = target
        out['scores'] = score_membership(attacks, target, x_mem, y_mem, x_non, y_non)
    return out


def run_all(eps_list=EPS_LIST, kinds=KINDS, seed=0, data_dir=os.path.join('data', 'MNIST'),
            out_dir='results', progress=None):
    """依次训练非私有、早停和各隐私预算下的 DP 模型，返回全部实验结果"""
    def say(msg):
        if progress:
            progress(msg)

    data, test = load_data(data_dir)
    rows = []
    for kind in kinds:
        for eps in (eps_list if kind == 'dp' else (None,)):
            label = {'plain': '非私有模型', 'early': '非私有+早停', 'dp': 'DP-SGD 模型'}[kind]
            say('正在训练：%s%s' % (label, '' if eps is None else '（ε=%.1f）' % eps))
            rows.append(run_one(kind, data, test, eps, seed))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'results.json'), 'w', encoding='utf-8') as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)
        with open(os.path.join(out_dir, 'results.csv'), 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['model', 'eps', 'sigma', 'test_acc', 'train_acc', 'attack',
                        'attack_acc', 'tpr', 'fpr', 'advantage'])
            for r in rows:
                for name, a in r['attacks'].items():
                    w.writerow([r['kind'], r['eps'], r['sigma'], '%.4f' % r['test_acc'],
                                '%.4f' % r['train_acc'], name, '%.4f' % a['acc'],
                                '%.4f' % a['tpr'], '%.4f' % a['fpr'], '%.4f' % a['advantage']])
    say('实验完成')
    return rows, data, test


def print_rows(rows):
    for r in rows:
        name = {'plain': '非私有', 'early': '早停', 'dp': 'DP'}[r['kind']]
        a = r['attacks']
        print('%-4s ε=%-5s σ=%-6s 训练=%s 测试=%.4f | 阈值攻击 acc=%.3f adv=%.3f | LR攻击 acc=%.3f adv=%.3f'
              % (name, '∞' if r['eps'] is None else '%.2f' % r['eps'],
                 '-' if r['sigma'] is None else '%.2f' % r['sigma'],
                 '%.4f' % r['train_acc'], r['test_acc'],
                 a['threshold']['acc'], a['threshold']['advantage'],
                 a['logistic']['acc'], a['logistic']['advantage']))
