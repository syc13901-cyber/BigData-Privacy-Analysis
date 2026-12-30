# -*- coding: utf-8 -*-
"""汇总三个随机种子的结果，生成均值±标准差表格与论文图表"""
import csv
import json
import os

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

LABELS = ['非私有', '早停', 'ε=8', 'ε=4', 'ε=2', 'ε=1', 'ε=0.5']
COLORS = ['#C0392B', '#E67E22', '#2471A3', '#2471A3', '#2471A3', '#2471A3', '#2471A3']


def load():
    seeds = []
    for s in (0, 1, 2):
        with open(os.path.join(RES, 'seed%d.json' % s), encoding='utf-8') as f:
            seeds.append(json.load(f))
    n_cfg = len(seeds[0])
    agg = []
    for i in range(n_cfg):
        item = dict(kind=seeds[0][i]['kind'], eps=seeds[0][i]['eps'],
                    sigma=seeds[0][i]['sigma'])
        for key in ('test_acc', 'train_acc'):
            vals = [seeds[s][i][key] for s in range(3)]
            item[key] = float(np.mean(vals))
            item[key + '_std'] = float(np.std(vals))
        for atk in ('threshold', 'logistic'):
            for metric in ('acc', 'advantage', 'auc', 'tpr1', 'tpr10'):
                vals = [seeds[s][i]['attacks'][atk][metric] for s in range(3)]
                item['%s_%s' % (atk, metric)] = float(np.mean(vals))
                item['%s_%s_std' % (atk, metric)] = float(np.std(vals))
        agg.append(item)
    return agg


def table(agg):
    headers = ['模型', '测试精度', '训练精度', '攻击准确率', '攻击优势', 'AUC', 'TPR@10%FPR', 'ε']
    lines = ['| ' + ' | '.join(headers) + ' |', '|' + '---|' * len(headers)]
    for i, a in enumerate(agg):
        for atk in ('threshold',):
            lines.append('| %s | %.2f%% | %.2f%% | %.2f%% | %.2f%% | %.3f | %.2f%% | %s |' % (
                LABELS[i], 100 * a['test_acc'], 100 * a['train_acc'],
                100 * a[atk + '_acc'], 100 * a[atk + '_advantage'], a[atk + '_auc'],
                100 * a[atk + '_tpr10'],
                '—' if a['eps'] is None else '%.1f' % a['eps']))
        lines.append('')
    text = '\n'.join(lines)
    with open(os.path.join(RES, 'summary.md'), 'w', encoding='utf-8') as f:
        f.write(text)
    with open(os.path.join(RES, 'summary.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(headers)
        for i, a in enumerate(agg):
            w.writerow([LABELS[i], '%.4f' % a['test_acc'], '%.4f' % a['train_acc'],
                        '%.4f' % a['threshold_acc'], '%.4f' % a['threshold_advantage'],
                        '%.4f' % a['threshold_auc'], '%.4f' % a['threshold_tpr10'],
                        a['eps']])
    return text


def figures(agg):
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.35), dpi=300)
    x = np.arange(len(agg))

    ax = axes[0]
    ax.bar(x, [100 * a['test_acc'] for a in agg], color=COLORS, width=0.68)
    ax.errorbar(x, [100 * a['test_acc'] for a in agg],
                yerr=[100 * a['test_acc_std'] for a in agg], fmt='none',
                ecolor='#33414F', capsize=2, lw=0.7)
    for i, a in enumerate(agg):
        ax.text(i, 100 * a['test_acc'] + 1.2, '%.1f' % (100 * a['test_acc']),
                ha='center', fontsize=6)
    ax.set_ylim(0, 105)
    ax.set_ylabel('测试准确率 (%)', fontsize=7)
    ax.set_title('分类效用', fontsize=8)

    ax = axes[1]
    ax.bar(x, [100 * a['threshold_advantage'] for a in agg], color=COLORS, width=0.68)
    ax.errorbar(x, [100 * a['threshold_advantage'] for a in agg],
                yerr=[100 * a['threshold_advantage_std'] for a in agg], fmt='none',
                ecolor='#33414F', capsize=2, lw=0.7)
    for i, a in enumerate(agg):
        ax.text(i, 100 * a['threshold_advantage'] + 0.2, '%.1f' % (100 * a['threshold_advantage']),
                ha='center', fontsize=6)
    ax.set_ylabel('攻击优势 (百分点)', fontsize=7)
    ax.set_title('成员推断优势', fontsize=8)

    ax = axes[2]
    ax.bar(x, [a['logistic_auc'] for a in agg], color=COLORS, width=0.68)
    ax.errorbar(x, [a['logistic_auc'] for a in agg],
                yerr=[a['logistic_auc_std'] for a in agg], fmt='none',
                ecolor='#33414F', capsize=2, lw=0.7)
    ax.axhline(0.5, color='#7F8C8D', ls='--', lw=0.8)
    ax.set_ylim(0.45, 0.62)
    ax.set_ylabel('攻击 AUC', fontsize=7)
    ax.set_title('逻辑回归攻击 AUC', fontsize=8)

    for ax in axes:
        ax.set_xticks(x)
        ax.set_xticklabels(LABELS, rotation=38, fontsize=6)
        ax.tick_params(axis='y', labelsize=6)
        ax.grid(True, axis='y', color='#E8ECEF', lw=0.6)
        ax.set_axisbelow(True)
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
    fig.tight_layout(w_pad=1.2)
    fig.savefig(os.path.join(RES, 'fig_privacy_utility.png'), bbox_inches='tight', facecolor='white')
    plt.close(fig)

    # ROC：非私有 vs DP(ε=2)，阈值攻击与 LR 攻击
    fig, ax = plt.subplots(figsize=(3.8, 2.9), dpi=300)
    with open(os.path.join(RES, 'seed0.json'), encoding='utf-8') as f:
        s0 = json.load(f)
    cases = [(0, 'threshold', '#C0392B', '-', '非私有·阈值'),
             (0, 'logistic', '#C0392B', '--', '非私有·LR'),
             (4, 'threshold', '#2471A3', '-', 'DP ε=2·阈值'),
             (4, 'logistic', '#2471A3', '--', 'DP ε=2·LR')]
    for idx, atk, color, ls, name in cases:
        z = np.load(os.path.join(RES, 'scores', 'seed0_%s_%s.npz' % (
            s0[idx]['kind'], 'inf' if s0[idx]['eps'] is None else '%.1f' % s0[idx]['eps'])))
        sm, sn = z['th_m' if atk == 'threshold' else 'lr_m'], z['th_n' if atk == 'threshold' else 'lr_n']
        fpr = np.linspace(0, 1, 301)
        tpr = [np.mean(sm > np.quantile(sn, 1 - f)) for f in fpr]
        ax.plot(fpr, tpr, color=color, ls=ls, lw=1.4,
                label='%s (AUC %.3f)' % (name, s0[idx]['attacks'][atk]['auc']))
    ax.plot([0, 1], [0, 1], ':', color='#95A5A6', lw=0.9, label='随机猜测')
    ax.set_xlabel('假阳性率 FPR', fontsize=7)
    ax.set_ylabel('真阳性率 TPR', fontsize=7)
    ax.set_title('成员推断攻击 ROC', fontsize=8)
    ax.legend(loc='lower right', fontsize=5.8, frameon=False)
    ax.tick_params(labelsize=6)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(RES, 'fig_roc.png'), bbox_inches='tight', facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    agg = load()
    with open(os.path.join(RES, 'aggregate.json'), 'w', encoding='utf-8') as f:
        json.dump(agg, f, ensure_ascii=False, indent=2)
    print(table(agg))
    figures(agg)
    print('aggregated', len(agg), 'configs')
