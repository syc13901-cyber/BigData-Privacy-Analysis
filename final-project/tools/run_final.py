# -*- coding: utf-8 -*-
"""最终实验：训练非私有/早停/五个隐私预算的 DP 模型，评估成员推断攻击并生成图表"""
import csv
import json
import os
import sys
import time

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dpguard import experiment as ex  # noqa: E402

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial']
plt.rcParams['axes.unicode_minus'] = False

OUT = os.path.join(ROOT, 'results')
os.makedirs(OUT, exist_ok=True)
DATA = os.path.join(ROOT, 'data', 'MNIST')


def main():
    t0 = time.time()
    data, test = ex.load_data(DATA, n=ex.N_TARGET)
    rows, score_rows = [], []
    for kind in ex.KINDS:
        for eps in (ex.EPS_LIST if kind == 'dp' else (None,)):
            label = {'plain': '非私有', 'early': '非私有+早停', 'dp': 'DP-SGD'}[kind]
            if eps is not None:
                label += ' (ε=%.1f)' % eps
            print('running', label, flush=True)
            r = ex.run_one(kind, data, test, eps=eps, seed=0, return_model=True,
                           progress=lambda m: print('  ', m, flush=True))
            score_rows.append(r.pop('scores'))
            r.pop('model')
            rows.append(r)
            print('  test=%.4f train=%.4f eps=%s sigma=%s | thr acc=%.3f adv=%.3f tpr1=%.3f auc=%.3f | lr adv=%.3f' % (
                r['test_acc'], r['train_acc'], r['eps'], r['sigma'],
                r['attacks']['threshold']['acc'], r['attacks']['threshold']['advantage'],
                r['attacks']['threshold']['tpr1'], r['attacks']['threshold']['auc'],
                r['attacks']['logistic']['advantage']), flush=True)
            with open(os.path.join(OUT, 'results.json'), 'w', encoding='utf-8') as f:
                json.dump(rows, f, ensure_ascii=False, indent=2)

    with open(os.path.join(OUT, 'results.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['model', 'eps', 'sigma', 'test_acc', 'train_acc', 'attack',
                    'attack_acc', 'tpr', 'fpr', 'advantage', 'auc', 'tpr1', 'tpr01'])
        for r in rows:
            for name, a in r['attacks'].items():
                w.writerow([r['kind'], r['eps'], r['sigma'], '%.4f' % r['test_acc'],
                            '%.4f' % r['train_acc'], name, '%.4f' % a['acc'],
                            '%.4f' % a['tpr'], '%.4f' % a['fpr'], '%.4f' % a['advantage'],
                            '%.4f' % a['auc'], '%.4f' % a['tpr1'], '%.4f' % a['tpr01']])

    make_figures(rows, score_rows)
    print('done in %.0fs' % (time.time() - t0), flush=True)


def make_figures(rows, score_rows):
    labels = ['非私有', '早停', 'ε=8', 'ε=4', 'ε=2', 'ε=1', 'ε=0.5']
    acc = [r['test_acc'] for r in rows]
    adv = [r['attacks']['threshold']['advantage'] for r in rows]
    tpr1 = [r['attacks']['threshold']['tpr1'] for r in rows]

    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.0), dpi=180)
    colors = ['#C0392B', '#E67E22', '#2471A3', '#2471A3', '#2471A3', '#2471A3', '#2471A3']
    ax = axes[0]
    ax.bar(range(len(acc)), [100 * a for a in acc], color=colors, width=0.68)
    for i, a in enumerate(acc):
        ax.text(i, 100 * a + 1, '%.1f' % (100 * a), ha='center', fontsize=7)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=35, fontsize=7)
    ax.set_ylabel('测试准确率 (%)', fontsize=8)
    ax.set_ylim(0, 105)
    ax.set_title('分类效用', fontsize=9)

    ax = axes[1]
    ax.plot(range(len(adv)), [100 * a for a in adv], 'o-', color='#C0392B', lw=1.6, ms=4)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=35, fontsize=7)
    ax.set_ylabel('攻击优势 (百分点)', fontsize=8)
    ax.set_title('成员推断优势', fontsize=9)
    ax.grid(True, color='#E8ECEF', lw=0.7)

    ax = axes[2]
    ax.plot(range(len(tpr1)), [100 * a for a in tpr1], 's-', color='#8E44AD', lw=1.6, ms=4)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=35, fontsize=7)
    ax.set_ylabel('TPR@1%FPR (%)', fontsize=8)
    ax.set_title('低误报率下的成员识别率', fontsize=9)
    ax.grid(True, color='#E8ECEF', lw=0.7)
    for ax in axes:
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, 'fig_privacy_utility.png'), bbox_inches='tight')
    plt.close(fig)

    # ROC：普通模型 vs DP(ε=2)
    i_plain = next(i for i, r in enumerate(rows) if r['kind'] == 'plain')
    i_dp2 = next(i for i, r in enumerate(rows)
                 if r['kind'] == 'dp' and abs(r['eps'] - 2.0) < 1e-3)
    fig, ax = plt.subplots(figsize=(4.2, 3.4), dpi=180)
    for idx, color, name in [(i_plain, '#C0392B', '非私有模型'),
                             (i_dp2, '#2471A3', 'DP-SGD (ε=2)')]:
        r = rows[idx]
        sm, sn = score_rows[idx]['threshold']
        fpr = np.linspace(0, 1, 401)
        tpr = [np.mean(sm > np.quantile(sn, 1 - f)) for f in fpr]
        ax.plot(fpr, tpr, color=color, lw=1.8,
                label='%s (AUC=%.3f)' % (name, r['attacks']['threshold']['auc']))
    ax.plot([0, 1], [0, 1], '--', color='#95A5A6', lw=1, label='随机猜测')
    ax.set_xlabel('假阳性率 FPR', fontsize=8)
    ax.set_ylabel('真阳性率 TPR', fontsize=8)
    ax.set_title('阈值攻击 ROC 曲线', fontsize=9)
    ax.legend(loc='lower right', fontsize=7, frameon=False)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, 'fig_roc.png'), bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    main()
