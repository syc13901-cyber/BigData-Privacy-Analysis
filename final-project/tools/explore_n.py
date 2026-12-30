# -*- coding: utf-8 -*-
"""探索目标模型训练集规模对攻击强度与 DP 精度的影响"""
import os
import sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dpguard import experiment as ex
from dpguard.data import load_mnist, make_datasets

xtr, ytr, xte, yte = load_data = load_mnist(os.path.join(ROOT, 'data', 'MNIST'))
test = (xte, yte)
for n in (2000, 4000, 6000):
    data = make_datasets(xtr, ytr, n_target=n, n_shadow_train=n)
    for kind, eps in [('plain', None), ('early', None), ('dp', 8.0), ('dp', 2.0)]:
        t = time.time()
        r = ex.run_one(kind, data, test, eps, seed=0)
        a, l = r['attacks']['threshold'], r['attacks']['logistic']
        print('n=%d %-5s eps=%s sigma=%s train=%.4f test=%.4f | thr acc=%.3f tpr=%.3f fpr=%.3f adv=%.3f | lr acc=%.3f adv=%.3f | %.0fs' % (
            n, kind, None if r['eps'] is None else round(r['eps'], 2), None if r['sigma'] is None else round(r['sigma'], 3),
            r['train_acc'], r['test_acc'], a['acc'], a['tpr'], a['fpr'], a['advantage'], l['acc'], l['advantage'], time.time() - t), flush=True)
