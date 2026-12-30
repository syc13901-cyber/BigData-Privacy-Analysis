# -*- coding: utf-8 -*-
"""绘制系统总体架构图（白底黑字，用于项目文档）"""
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

fig, ax = plt.subplots(figsize=(7.2, 3.1), dpi=300)
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.4)
ax.axis('off')


def box(x, y, w, h, title, lines):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.06',
                                linewidth=0.9, edgecolor='#33414F', facecolor='#F7F9FB'))
    ax.text(x + w / 2, y + h - 0.16, title, ha='center', va='top',
            fontsize=8.2, color='#10243E', fontweight='bold')
    ax.text(x + w / 2, y + h - 0.44, '\n'.join(lines), ha='center', va='top',
            fontsize=6.8, color='#33414F', linespacing=1.35)


box(0.15, 2.55, 2.45, 1.55, '数据层',
    ['MNIST 60 000 张', '目标训练集 4 000', '成员 / 非成员各 4 000', '影子训练/留出各 4×4 000'])
box(3.15, 2.55, 3.05, 1.55, '模型与训练层',
    ['MLP 784-128-10（NumPy 手写）', '普通 SGD / 早停', 'DP-SGD：逐样本裁剪 C', '高斯噪声 N(0, σ²C²)'])
box(6.75, 2.55, 3.1, 1.55, '应用层',
    ['Tkinter 桌面程序', '参数配置与训练监控', '攻击评估与对比实验', '结果 JSON 导出'])
box(3.15, 0.55, 3.05, 1.35, '隐私会计',
    ['RDP 矩估计', 'ε = min_α [T·ε_RDP(α)', '+ log(1/δ)/(α−1)]'])
box(6.75, 0.55, 3.1, 1.35, '攻击评估',
    ['4 个影子模型 → 阈值 / LR 攻击', 'TPR、FPR、优势、AUC', '成员/非成员置信度分布'])
box(0.15, 0.55, 2.45, 1.35, '结果分析',
    ['隐私-效用权衡曲线', 'ROC 与低误报率 TPR', '精度、ε、σ 对照表'])


def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=7,
                                 linewidth=0.8, color='#5A6B7B', shrinkA=1, shrinkB=1))


arrow(2.62, 3.32, 3.12, 3.32)
arrow(6.22, 3.32, 6.72, 3.32)
arrow(4.67, 2.52, 4.67, 1.93)
arrow(6.22, 1.22, 6.72, 1.22)
arrow(2.62, 1.22, 3.12, 1.22)
arrow(6.75, 1.9, 6.75, 2.52)
arrow(3.15, 1.22, 2.62, 1.22)
ax.text(8.3, 2.05, '评估结果回传界面', fontsize=6.5, color='#5A6B7B', ha='center')

fig.savefig(os.path.join(ROOT, 'results', 'fig_arch.png'),
            bbox_inches='tight', facecolor='white')
print('ok')
