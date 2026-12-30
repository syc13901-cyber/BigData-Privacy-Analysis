# -*- coding: utf-8 -*-
"""在 CIFAR-10 上探索训练集规模、模型宽度对攻击强度与 DP 精度的影响"""
import os
import sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dpguard.data import load_cifar10, make_datasets
from dpguard.model import MLP, train
from dpguard.privacy import find_noise_multiplier
from dpguard.attack import fit_attacks, evaluate_attacks

xtr, ytr, xte, yte = load_cifar10(os.path.join(ROOT, 'data', 'cifar10'))
test = (xte, yte)


def make_fn(kind, sigma=0.0, clip=4.0, lr=0.5, hidden=256, epochs=60, blr=0.1, batch=128, dp_epochs=40, lot=250):
    if kind == 'dp':
        def fn(x, y, seed):
            m = MLP(3072, hidden, 10, seed)
            train(m, x, y, dp_epochs, lr, batch=lot, clip=clip, noise=sigma, seed=seed)
            return m
    else:
        def fn(x, y, seed):
            m = MLP(3072, hidden, 10, seed)
            if kind == 'early':
                nv = len(y) // 10
                train(m, x[nv:], y[nv:], epochs, blr, batch, seed=seed, val=(x[:nv], y[:nv]), patience=3)
            else:
                train(m, x, y, epochs, blr, batch, seed=seed)
            return m
    return fn


def run(n, kind, eps=None, **kw):
    t = time.time()
    data = make_datasets(xtr, ytr, n_target=n, n_shadow_train=n)
    x, y = data['target_train']
    if kind == 'dp':
        q, steps = 250 / n, int(round(kw.get('dp_epochs', 40) * n / 250))
        sigma = find_noise_multiplier(q, steps, eps)
        fn = make_fn(kind, sigma=sigma, **kw)
    else:
        sigma = None
        fn = make_fn(kind, **kw)
    target = fn(x, y, 0)
    xm, ym = (x[len(y) // 10:], y[len(y) // 10:]) if kind == 'early' else (x, y)
    xn, yn = data['target_out']
    att = fit_attacks(fn, data, 0)
    res = evaluate_attacks(att, target, xm, ym, xn[:len(xm)], yn[:len(xm)])
    a, l = res['threshold'], res['logistic']
    print('n=%d %-5s eps=%s sig=%s train=%.4f test=%.4f | thr acc=%.3f tpr=%.3f fpr=%.3f adv=%.3f | lr acc=%.3f adv=%.3f | %.0fs %s' % (
        n, kind, eps, None if sigma is None else round(sigma, 2), target.accuracy(xm, ym), target.accuracy(*test),
        a['acc'], a['tpr'], a['fpr'], a['advantage'], l['acc'], l['advantage'], time.time() - t, kw), flush=True)


for n in (10000,):
    for kind, eps in [('plain', None), ('early', None), ('dp', 8.0), ('dp', 2.0)]:
        run(n, kind, eps)
