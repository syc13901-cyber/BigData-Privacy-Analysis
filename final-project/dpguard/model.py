# -*- coding: utf-8 -*-
"""多层感知机及其普通 SGD / 差分隐私 DP-SGD 训练"""
import numpy as np


class MLP:
    """n_in → hidden → n_out 的多层感知机，前向传播与反向传播均用 NumPy 手写实现"""

    def __init__(self, n_in=784, hidden=128, n_out=10, seed=0):
        rng = np.random.default_rng(seed)
        # He 初始化：稳定训练初期的激活值尺度
        self.W1 = rng.standard_normal((n_in, hidden)) * np.sqrt(2.0 / n_in)
        self.b1 = np.zeros(hidden)
        self.W2 = rng.standard_normal((hidden, n_out)) * np.sqrt(2.0 / hidden)
        self.b2 = np.zeros(n_out)

    def forward(self, x):
        """返回 softmax 概率 p 与隐藏层激活 a"""
        z = x @ self.W1 + self.b1
        a = np.maximum(z, 0.0)                        # ReLU
        logits = a @ self.W2 + self.b2
        logits = logits - logits.max(axis=1, keepdims=True)   # 防止 exp 溢出
        p = np.exp(logits)
        p = p / p.sum(axis=1, keepdims=True)
        return p, a

    def backward(self, x, a, p, y):
        """返回每个样本在输出层、隐藏层的误差项（即单个样本损失对 logits、隐藏层输入的梯度）"""
        d2 = p.copy()
        d2[np.arange(len(y)), y] -= 1.0               # 交叉熵对 logits 的梯度：p - y
        d1 = (d2 @ self.W2.T) * (a > 0)               # 经过 ReLU 的反向传播
        return d2, d1

    def grad_sq_norms(self, x, a, d2, d1):
        """
        逐样本梯度的平方范数。样本 i 对 W1 的梯度是外积 x_i·d1_i^T，
        其 Frobenius 范数平方等于 ||x_i||²·||d1_i||²，因此不必显式构造逐样本梯度张量。
        """
        s2 = (d2 * d2).sum(axis=1)
        s1 = (d1 * d1).sum(axis=1)
        return s2 * (1.0 + (a * a).sum(axis=1)) + s1 * (1.0 + (x * x).sum(axis=1))

    def step(self, x, y, lr, clip=None, noise=0.0, rng=None, lot=0):
        """
        一次参数更新。clip=None 时为普通的小批量 SGD；
        给定 clip=C 时执行 DP-SGD：先把逐样本梯度裁剪到范数不超过 C，再对梯度和加高斯噪声。
        """
        p, a = self.forward(x)
        d2, d1 = self.backward(x, a, p, y)
        noise_std = 0.0
        if clip is None:
            denom = float(len(y))                     # 普通训练：按实际批大小取平均
        else:
            coef = np.minimum(1.0, clip / np.sqrt(self.grad_sq_norms(x, a, d2, d1) + 1e-12))
            d2 = d2 * coef[:, None]                   # 裁剪：g_i ← g_i · min(1, C/||g_i||)
            d1 = d1 * coef[:, None]
            denom = float(lot)                        # DP 训练：按期望批大小归一化
            noise_std = noise * clip                  # 噪声标准差 = σ·C
        gw1 = x.T @ d1
        gb1 = d1.sum(axis=0)
        gw2 = a.T @ d2
        gb2 = d2.sum(axis=0)
        if noise_std > 0.0:                           # 每个坐标独立加 N(0, (σC)²)
            gw1 += rng.standard_normal(gw1.shape) * noise_std
            gb1 += rng.standard_normal(gb1.shape) * noise_std
            gw2 += rng.standard_normal(gw2.shape) * noise_std
            gb2 += rng.standard_normal(gb2.shape) * noise_std
        k = lr / denom
        self.W1 -= k * gw1
        self.b1 -= k * gb1
        self.W2 -= k * gw2
        self.b2 -= k * gb2

    def predict(self, x, batch=2000):
        """分批前向传播，返回 softmax 概率矩阵"""
        out = np.empty((len(x), self.W2.shape[1]))
        for s in range(0, len(x), batch):
            out[s:s + batch] = self.forward(x[s:s + batch])[0]
        return out

    def accuracy(self, x, y):
        return float(np.mean(self.predict(x).argmax(axis=1) == y))

    def metrics(self, x, y):
        """一次前向传播同时返回分类精度与交叉熵损失，供训练曲线使用"""
        p = self.predict(x)
        acc = float(np.mean(p.argmax(axis=1) == y))
        loss = float(-np.mean(np.log(p[np.arange(len(y)), y] + 1e-12)))
        return acc, loss

    def params(self):
        return (self.W1, self.b1, self.W2, self.b2)

    def set_params(self, params):
        self.W1, self.b1, self.W2, self.b2 = params


def train(model, x, y, epochs, lr, batch=128, clip=None, noise=0.0, seed=0,
          val=None, patience=0, on_epoch=None):
    """
    训练模型并返回按轮记录的历史（训练精度、验证精度）。
      普通 SGD：每轮打乱数据后按 batch 切分。
      DP-SGD  ：每一步以概率 q = batch/n 独立抽取每个样本（泊松采样），
                共训练 epochs·n/batch 步；batch 表示期望批大小。
    给定 val=(x_val, y_val) 且 patience>0 时启用早停：验证精度连续 patience 轮
    没有提升就停止训练，并恢复验证精度最高的参数。
    """
    rng = np.random.default_rng(seed)
    n = len(x)
    dp = clip is not None
    q = batch / n
    steps_per_epoch = (n // batch) if not dp else int(round(n / batch))
    history = []
    best_acc, best_params, wait = -1.0, None, 0

    def end_of_epoch(ep):
        nonlocal best_acc, best_params, wait
        train_acc, train_loss = model.metrics(x, y)
        rec = {'epoch': ep + 1, 'train_acc': train_acc, 'train_loss': train_loss,
               'val_acc': None, 'val_loss': None}
        if val is not None:
            rec['val_acc'], rec['val_loss'] = model.metrics(*val)
            if rec['val_acc'] > best_acc:
                best_acc, best_params, wait = rec['val_acc'], model.params(), 0
            else:
                wait += 1
        history.append(rec)
        if on_epoch:
            on_epoch(rec)
        return patience > 0 and wait >= patience

    if not dp:
        for ep in range(epochs):
            order = rng.permutation(n)
            for s in range(steps_per_epoch):
                idx = order[s * batch:(s + 1) * batch]
                model.step(x[idx], y[idx], lr)
            if end_of_epoch(ep):
                break
    else:
        total = int(round(epochs * n / batch))
        for t in range(total):
            idx = np.flatnonzero(rng.random(n) < q)   # 泊松采样：每个样本独立以概率 q 入选
            if len(idx) > 0:
                model.step(x[idx], y[idx], lr, clip=clip, noise=noise, rng=rng, lot=batch)
            if (t + 1) % steps_per_epoch == 0 and end_of_epoch((t + 1) // steps_per_epoch - 1):
                break
    if patience > 0 and best_params is not None:
        model.set_params(best_params)
    return history
