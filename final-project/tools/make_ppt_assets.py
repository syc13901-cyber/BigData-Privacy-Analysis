# -*- coding: utf-8 -*-
"""生成 PPT 专用图表与封面背景"""
import json
import os

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
ASSETS = os.path.join(ROOT, 'ppt', 'assets')
os.makedirs(ASSETS, exist_ok=True)

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial']
plt.rcParams['axes.unicode_minus'] = False

with open(os.path.join(RES, 'aggregate.json'), encoding='utf-8') as f:
    A = json.load(f)

LABELS = ['非私有', '早停', 'ε=8', 'ε=4', 'ε=2', 'ε=1', 'ε=0.5']
COLORS = ['#C0392B', '#D68910', '#1F6FEB', '#1F6FEB', '#1F6FEB', '#1F6FEB', '#1F6FEB']


def style(ax):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#B7C2CD')
    ax.spines['bottom'].set_color('#B7C2CD')
    ax.tick_params(colors='#34424F', labelsize=11)
    ax.grid(True, axis='y', color='#E4EAF0', lw=0.8)
    ax.set_axisbelow(True)


def tradeoff():
    fig, axes = plt.subplots(1, 2, figsize=(9.8, 4.05), dpi=220)
    x = np.arange(len(A))
    acc = [100 * a['test_acc'] for a in A]
    adv = [100 * a['threshold_advantage'] for a in A]

    ax = axes[0]
    ax.bar(x, acc, color=COLORS, width=0.67)
    for i, v in enumerate(acc):
        ax.text(i, v + 1.1, '%.1f' % v, ha='center', va='bottom', fontsize=9.2, color='#1B2733')
    ax.set_ylim(0, 108)
    ax.set_ylabel('测试准确率 (%)', fontsize=11.5, color='#34424F')
    ax.set_title('分类效用', fontsize=13, color='#0B1B2B', pad=8)
    ax.set_xticks(x)
    ax.set_xticklabels(LABELS, fontsize=10.2)
    style(ax)

    ax = axes[1]
    ax.bar(x, adv, color=COLORS, width=0.67)
    for i, v in enumerate(adv):
        ax.text(i, v + 0.12, '%.1f' % v, ha='center', va='bottom', fontsize=9.2, color='#1B2733')
    ax.set_ylim(0, 10.4)
    ax.set_ylabel('攻击优势 (百分点)', fontsize=11.5, color='#34424F')
    ax.set_title('成员推断优势', fontsize=13, color='#0B1B2B', pad=8)
    ax.set_xticks(x)
    ax.set_xticklabels(LABELS, fontsize=10.2)
    style(ax)

    fig.text(0.5, 0.008, 'MNIST · 3 个随机种子均值 · 非私有 / 早停 / DP-SGD',
             ha='center', fontsize=8.2, color='#7A8896')
    fig.tight_layout(rect=[0, 0.035, 1, 1], w_pad=2.2)
    fig.savefig(os.path.join(ASSETS, 'slide_tradeoff.png'), facecolor='white',
                bbox_inches='tight')
    plt.close(fig)


def roc():
    with open(os.path.join(RES, 'seed0.json'), encoding='utf-8') as f:
        s0 = json.load(f)
    plain = s0[0]
    dp2 = s0[4]
    fig, ax = plt.subplots(figsize=(6.1, 4.55), dpi=220)

    def curve(scores, key):
        sm, sn = scores[key + '_m'], scores[key + '_n']
        fpr = np.linspace(0, 1, 401)
        tpr = [np.mean(sm > np.quantile(sn, 1 - f)) for f in fpr]
        return fpr, tpr

    pz = np.load(os.path.join(RES, 'scores', 'seed0_plain_inf.npz'))
    dz = np.load(os.path.join(RES, 'scores', 'seed0_dp_2.0.npz'))
    cases = [(pz, 'th', '#C0392B', '-', '非私有 · 阈值 (AUC %.3f)' % plain['attacks']['threshold']['auc']),
             (pz, 'lr', '#C0392B', '--', '非私有 · LR (AUC %.3f)' % plain['attacks']['logistic']['auc']),
             (dz, 'th', '#1F6FEB', '-', 'DP ε=2 · 阈值 (AUC %.3f)' % dp2['attacks']['threshold']['auc']),
             (dz, 'lr', '#1F6FEB', '--', 'DP ε=2 · LR (AUC %.3f)' % dp2['attacks']['logistic']['auc'])]
    for z, key, color, ls, label in cases:
        fpr, tpr = curve(z, key)
        ax.plot(fpr, tpr, color=color, ls=ls, lw=2.0, label=label)
    ax.plot([0, 1], [0, 1], ':', color='#9AA7B4', lw=1.2, label='随机猜测')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.01)
    ax.set_xlabel('假阳性率 FPR', fontsize=11.5, color='#34424F')
    ax.set_ylabel('真阳性率 TPR', fontsize=11.5, color='#34424F')
    ax.legend(loc='lower right', fontsize=8.6, frameon=False)
    ax.tick_params(labelsize=10)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, 'slide_roc.png'), facecolor='white', bbox_inches='tight')
    plt.close(fig)


def cover():
    fig = plt.figure(figsize=(13.333, 7.5), dpi=180)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    fig.patch.set_facecolor('#0B1B2B')
    ax.set_facecolor('#0B1B2B')

    # 右侧的抽象节点网络
    rng = np.random.default_rng(7)
    n = 34
    xs = rng.uniform(0.58, 0.97, n)
    ys = rng.uniform(0.08, 0.92, n)
    for i in range(n):
        for j in range(i + 1, n):
            d = np.hypot(xs[i] - xs[j], ys[i] - ys[j])
            if d < 0.105:
                ax.plot([xs[i], xs[j]], [ys[i], ys[j]], color='#2A6F8F',
                        lw=0.55, alpha=0.45, zorder=1)
    ax.scatter(xs, ys, s=26, facecolors='#1B4F6B', edgecolors='#49B6C9',
               linewidths=0.8, alpha=0.9, zorder=2)
    # 几个高亮节点
    for k in (3, 9, 17, 25):
        ax.add_patch(Circle((xs[k], ys[k]), 0.017, fill=False, ec='#7FE0D4',
                            lw=1.1, alpha=0.75, zorder=3))
    # 左下细线
    ax.plot([0.065, 0.34], [0.115, 0.115], color='#2E8C9E', lw=1.2, alpha=0.65)
    fig.savefig(os.path.join(ASSETS, 'cover_bg.png'), facecolor='#0B1B2B')
    plt.close(fig)


if __name__ == '__main__':
    tradeoff()
    roc()
    cover()
    print('assets done')
