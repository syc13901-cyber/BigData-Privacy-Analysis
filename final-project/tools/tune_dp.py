# -*- coding: utf-8 -*-
"""DP-SGD 超参数网格搜索：固定隐私预算 ε，在独立验证集上选择裁剪阈值 C 与学习率"""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dpguard import experiment as ex

data, test = ex.load_data(os.path.join(ROOT, 'data', 'MNIST'))
x, y = data['target_train']
xv, yv = data['val']
best = {}
for eps in ex.EPS_LIST:
    budget = ex.dp_budget(len(y), eps)
    rows = []
    t0 = time.time()
    for clip in (2.0, 4.0, 8.0):
        for lr in (0.25, 0.5, 1.0):
            fn = ex.make_train_fn('dp', sigma=budget['sigma'], clip=clip, lr=lr)
            model = fn(x, y, 0)
            acc = model.accuracy(xv, yv)
            rows.append(dict(clip=clip, lr=lr, val_acc=acc))
            print('eps=%.1f sigma=%.3f C=%.0f lr=%.2f val=%.4f' %
                  (eps, budget['sigma'], clip, lr, acc), flush=True)
    rows.sort(key=lambda r: -r['val_acc'])
    best[str(eps)] = dict(sigma=budget['sigma'], **rows[0])
    print('BEST eps=%.1f -> C=%.1f lr=%.2f val=%.4f (%.0fs)' %
          (eps, rows[0]['clip'], rows[0]['lr'], rows[0]['val_acc'], time.time() - t0), flush=True)

with open(os.path.join(ROOT, 'tools', 'tune_dp.json'), 'w', encoding='utf-8') as f:
    json.dump(best, f, ensure_ascii=False, indent=2)
print(json.dumps(best, ensure_ascii=False, indent=2))
