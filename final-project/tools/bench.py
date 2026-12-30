# -*- coding: utf-8 -*-
"""快速冒烟测试：跑一个普通模型和一个 DP 模型，检查精度、攻击指标与耗时"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dpguard import experiment as ex

t0 = time.time()
data, test = ex.load_data(os.path.join(ROOT, 'data', 'MNIST'))
print('load %.1fs' % (time.time() - t0), flush=True)
for kind, eps in [('plain', None), ('dp', 8.0)]:
    t = time.time()
    r = ex.run_one(kind, data, test, eps, seed=0)
    a = r['attacks']
    print('%-5s eps=%s sigma=%s train=%.4f test=%.4f | thr acc=%.3f tpr=%.3f fpr=%.3f adv=%.3f | lr acc=%.3f adv=%.3f | %.1fs' % (
        kind, r['eps'], None if r['sigma'] is None else round(r['sigma'], 3), r['train_acc'], r['test_acc'],
        a['threshold']['acc'], a['threshold']['tpr'], a['threshold']['fpr'], a['threshold']['advantage'],
        a['logistic']['acc'], a['logistic']['advantage'], time.time() - t), flush=True)
