# -*- coding: utf-8 -*-
"""差分隐私预算计算：基于 Rényi 差分隐私（RDP）的矩估计（moments accountant）"""
import numpy as np
from scipy.special import gammaln, logsumexp


def rdp_one_step(q, sigma, alpha):
    """
    泊松采样（采样率 q）+ 高斯噪声（噪声乘子 σ）机制单步更新的 RDP 值 ε(α)，α 为不小于 2 的整数。
    记相邻数据集上的输出分布为 μ1、μ0，由二项式展开可得 α 阶矩的上界
        E[(μ1/μ0)^α] ≤ Σ_{k=0}^{α} C(α,k)·(1-q)^(α-k)·q^k·exp((k²-k)/(2σ²))，
    取对数再除以 (α-1) 即为这一步的 RDP。全部计算在对数域完成，避免 exp 上溢。
    """
    if q <= 0.0:
        return 0.0
    if q >= 1.0:                                     # 不做采样：退化为高斯机制 α/(2σ²)
        return alpha / (2.0 * sigma * sigma)
    k = np.arange(alpha + 1)
    log_binom = gammaln(alpha + 1) - gammaln(k + 1) - gammaln(alpha - k + 1)
    log_terms = (log_binom + (alpha - k) * np.log1p(-q) + k * np.log(q)
                 + (k * k - k) / (2.0 * sigma * sigma))
    return float(logsumexp(log_terms) / (alpha - 1.0))


def compute_epsilon(q, sigma, steps, delta=1e-5, alphas=None):
    """
    矩估计：RDP 在多次组合下线性相加，再换算为 (ε, δ)-差分隐私
        ε = min_α [ steps·ε_RDP(α) + log(1/δ)/(α-1) ]。
    返回 (ε, 使上式取最小值的阶数 α)。
    """
    if alphas is None:
        alphas = np.unique(np.round(np.logspace(np.log10(2), np.log10(4096), 240)).astype(int))
    alphas = np.asarray(alphas, dtype=int)
    rdp = np.array([rdp_one_step(q, sigma, int(a)) for a in alphas])
    eps = steps * rdp + np.log(1.0 / delta) / (alphas - 1.0)
    i = int(np.argmin(eps))
    return float(eps[i]), int(alphas[i])


def find_noise_multiplier(q, steps, target_eps, delta=1e-5, tol=1e-4, alphas=None):
    """二分查找使 ε 不超过 target_eps 的最小噪声乘子 σ（ε 随 σ 增大而单调减小）"""
    lo, hi = 0.01, 1024.0
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if compute_epsilon(q, mid, steps, delta, alphas=alphas)[0] > target_eps:
            lo = mid
        else:
            hi = mid
    return hi
