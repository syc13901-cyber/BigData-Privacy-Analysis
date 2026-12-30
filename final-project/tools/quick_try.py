# -*- coding: utf-8 -*-
import os
import sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dpguard import experiment as ex
t = time.time()
data, test = ex.load_data(os.path.join(ROOT, 'data', 'MNIST'))
print('load %.1fs' % (time.time() - t))
for kind, eps in [('plain', None), ('early', None), ('dp', 8.0), ('dp', 2.0), ('dp', 0.5)]:
    t = time.time()
    r = ex.run_one(kind, data, test, eps, seed=0)
    a = r['attacks']
    print('%-5s eps=%s sigma=%s train=%.4f test=%.4f | thr acc=%.3f tpr=%.3f fpr=%.3f adv=%.3f | lr acc=%.3f adv=%.3f | %.1fs' % (
        kind, r['eps'], None if r['sigma'] is None else round(r['sigma'], 3), r['train_acc'], r['test_acc'],
        a['threshold']['acc'], a['threshold']['tpr'], a['threshold']['fpr'], a['threshold']['advantage'],
        a['logistic']['acc'], a['logistic']['advantage'], time.time() - t))
