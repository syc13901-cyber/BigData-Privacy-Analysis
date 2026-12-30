# -*- coding: utf-8 -*-
"""录制 DPGuard 程序演示的原始屏幕视频，并记录各阶段时间戳"""
import ctypes
import json
import os
import sys
import threading
import time

import cv2
import numpy as np
from PIL import ImageGrab

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

import app as gui

OUT_DIR = os.path.join(ROOT, 'ppt', 'demo')
os.makedirs(OUT_DIR, exist_ok=True)
RAW = os.path.join(OUT_DIR, 'demo_raw.mp4')
EVENTS = os.path.join(OUT_DIR, 'demo_events.json')

a = gui.DPGuardApp()
a.geometry('1280x820+40+40')
a.attributes('-topmost', True)
a.update()
time.sleep(1.0)

x, y = a.winfo_rootx(), a.winfo_rooty()
w, h = a.winfo_width(), a.winfo_height()
print('bbox', x, y, w, h, flush=True)

writer = cv2.VideoWriter(RAW, cv2.VideoWriter_fourcc(*'mp4v'), 10, (w, h))
stop = False
start = time.time()
events = {}


def mark(name):
    events[name] = round(time.time() - start, 3)


def capture():
    while not stop:
        t = time.time()
        try:
            img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
            frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
            writer.write(frame)
        except Exception:
            pass
        dt = time.time() - t
        if dt < 0.1:
            time.sleep(0.1 - dt)


th = threading.Thread(target=capture, daemon=True)
th.start()
mark('capture_start')


def poll(cond, cb, after=0.25, tries=0):
    if cond():
        cb()
    elif tries > 1600:
        print('TIMEOUT', flush=True)
        finish()
    else:
        a.after(int(after * 1000), lambda: poll(cond, cb, after, tries + 1))


def finish():
    global stop
    if stop:
        return
    mark('end')
    stop = True
    time.sleep(0.3)
    writer.release()
    with open(EVENTS, 'w', encoding='utf-8') as f:
        json.dump(events, f, ensure_ascii=False, indent=2)
    print('events', json.dumps(events, ensure_ascii=False), flush=True)
    try:
        a.destroy()
    except Exception:
        pass


def step_train_plain():
    a.n_var.set('4000')
    a.hidden_var.set('128')
    a.mode_var.set('plain')
    a.lr_var.set('0.1')
    a.epochs_var.set('60')
    mark('plain_start')
    a.start_train()
    poll(lambda: (not a.busy) and a.target_info is not None, step_plain_done)


def step_plain_done():
    mark('plain_done')
    a.after(1800, step_attack)


def step_attack():
    mark('attack_start')
    a.start_attack()
    a.nb.select(a.tab_attack)
    a.after(1000, lambda: poll(lambda: not a.busy and a.attack_metrics is not None, step_attack_done))


def step_attack_done():
    mark('attack_done')
    a.nb.select(a.tab_attack)
    a.after(3200, step_dp_config)


def step_dp_config():
    a.mode_var.set('dp')
    a._mode_changed()
    a.eps_var.set('2.0')
    a.clip_var.set('2.0')
    a.lr_var.set('0.25')
    a.epochs_var.set('40')
    mark('dp_start')
    a.start_train()
    a.after(1000, lambda: poll(
        lambda: (not a.busy) and a.target_info is not None and a.target_info.get('eps') is not None,
        step_dp_done))


def step_dp_done():
    mark('dp_done')
    a.after(1800, step_dp_attack)


def step_dp_attack():
    mark('dp_attack_start')
    a.start_attack()
    a.nb.select(a.tab_attack)
    a.after(1000, lambda: poll(lambda: not a.busy and a.attack_metrics is not None, step_dp_attack_done))


def step_dp_attack_done():
    mark('dp_attack_done')
    a.nb.select(a.tab_attack)
    a.after(8000, step_budget)


def step_budget():
    mark('budget_start')
    a.nb.select(a.tab_budget)
    a._refresh_budget()
    a.after(3000, finish)


a.after(800, step_train_plain)
a.after(180000, finish)
a.mainloop()
