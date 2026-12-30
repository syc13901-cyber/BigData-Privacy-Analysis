# -*- coding: utf-8 -*-
"""多随机种子重复实验：python run_seed.py <seed> <out.json> <score_dir>"""
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dpguard import experiment as ex  # noqa: E402


def main():
    seed = int(sys.argv[1])
    out_json = sys.argv[2]
    score_dir = sys.argv[3]
    os.makedirs(score_dir, exist_ok=True)
    data, test = ex.load_data(os.path.join(ROOT, 'data', 'MNIST'), n=ex.N_TARGET)
    rows = []
    t0 = time.time()
    for kind in ex.KINDS:
        for eps in (ex.EPS_LIST if kind == 'dp' else (None,)):
            r = ex.run_one(kind, data, test, eps=eps, seed=seed, return_model=True)
            sc = r.pop('scores')
            r.pop('model')
            tag = '%s_%s' % (kind, 'inf' if eps is None else '%.1f' % eps)
            np.savez_compressed(
                os.path.join(score_dir, 'seed%d_%s.npz' % (seed, tag)),
                th_m=sc['threshold'][0], th_n=sc['threshold'][1],
                lr_m=sc['logistic'][0], lr_n=sc['logistic'][1])
            rows.append(r)
            print('[seed %d] %-5s eps=%-4s test=%.4f adv=%.3f auc_thr=%.3f auc_lr=%.3f (%.0fs)'
                  % (seed, kind, 'inf' if eps is None else '%.1f' % eps, r['test_acc'],
                     r['attacks']['threshold']['advantage'],
                     r['attacks']['threshold']['auc'],
                     r['attacks']['logistic']['auc'], time.time() - t0), flush=True)
            with open(out_json, 'w', encoding='utf-8') as f:
                json.dump(rows, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
