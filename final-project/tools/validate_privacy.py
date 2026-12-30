# -*- coding: utf-8 -*-
"""
独立验证隐私会计的正确性：
1) 与数值积分结果对比：在退化的一维情形下直接计算 α 阶矩 E[(μ1/μ0)^α]，
   其中 μ0 = N(0, σ²)，μ1 = (1-q)·N(0, σ²) + q·N(1, σ²)（相邻数据集只差一个范数为 1 的梯度）；
2) 检查不采样 (q=1) 时退化为高斯机制的解析结果 α/(2σ²)。
"""
import os
import sys

import numpy as np
from scipy.special import logsumexp

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dpguard.privacy import rdp_one_step, compute_epsilon, find_noise_multiplier  # noqa: E402

SQ2PI = np.sqrt(2.0 * np.pi)


def numeric_rdp(q, sigma, alpha):
    """在对数域上用分段 Gauss-Legendre 求积计算 α 阶矩，避免上下溢出"""
    def log_integrand(x):
        log_phi0 = -0.5 * (x / sigma) ** 2 - np.log(sigma * SQ2PI)
        log_ratio = np.logaddexp(np.log1p(-q), np.log(q) + (2.0 * x - 1.0) / (2.0 * sigma * sigma))
        return log_phi0 + alpha * log_ratio
    # 被积函数的主峰位于 x≈α 的远尾（σ 较小时远离均值），需在足够宽的区间上积分
    nodes, weights = np.polynomial.legendre.leggauss(24)
    edges = np.linspace(-10.0 * sigma, alpha + 30.0, 3001)
    half = 0.5 * np.diff(edges)
    xs = half[:, None] * nodes[None, :] + 0.5 * (edges[:-1] + edges[1:])[:, None]
    lw = np.log(weights)[None, :] + np.log(half)[:, None]      # 权重在对数域相加
    log_val = logsumexp(log_integrand(xs) + lw)
    return float(log_val) / (alpha - 1.0)


def main():
    print('== 1) 与数值积分对比（每步 RDP） ==')
    worst = 0.0
    for q in (0.01, 0.025, 0.1):
        for sigma in (0.5, 1.0, 4.0):
            for alpha in (2, 3, 5, 10, 20):
                ours, ref = rdp_one_step(q, sigma, alpha), numeric_rdp(q, sigma, alpha)
                worst = max(worst, abs(ours - ref))
                if alpha in (2, 10):
                    print('q=%.3f σ=%.1f α=%2d  公式=%.6f  数值积分=%.6f  差=%.1e'
                          % (q, sigma, alpha, ours, ref, ours - ref))
    print('最大绝对误差: %.3e' % worst)

    print('== 2) q=1 时应等于高斯机制 α/(2σ²) ==')
    for alpha in (2, 8, 32):
        print('α=%2d  ours=%.6f  exact=%.6f' % (alpha, rdp_one_step(1.0, 2.0, alpha), alpha / 8.0))

    print('== 3) ε 随 σ、步数的变化（单调性） ==')
    for steps in (400, 1600, 6400):
        print('steps=%5d  ' % steps + '  '.join('σ=%.1f→ε=%.3f' % (s, compute_epsilon(0.025, s, steps)[0])
                                                for s in (0.5, 1.0, 2.0, 4.0, 8.0)))
    for target in (8.0, 4.0, 2.0, 1.0, 0.5):
        s = find_noise_multiplier(0.025, 1600, target)
        e, a = compute_epsilon(0.025, s, 1600)
        print('目标 ε=%.1f → σ=%.4f，核算 ε=%.4f（最优 α=%d）' % (target, s, e, a))


if __name__ == '__main__':
    main()
