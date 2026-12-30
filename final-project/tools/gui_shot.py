# -*- coding: utf-8 -*-
"""自动操作 GUI 并截取真实运行画面（用于项目文档）"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import ctypes

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

from PIL import ImageGrab
import app as gui

OUT = os.path.join(ROOT, 'results', 'screenshots')
os.makedirs(OUT, exist_ok=True)


def main():
    a = gui.DPGuardApp()
    a.attributes('-topmost', True)

    def shot(name):
        a.lift()
        a.focus_force()
        a.update_idletasks()
        a.update()
        time.sleep(0.6)
        x, y = a.winfo_rootx(), a.winfo_rooty()
        w, h = a.winfo_width(), a.winfo_height()
        path = os.path.join(OUT, name)
        ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(path)
        print('saved', path, (w, h), flush=True)

    def poll(cond, cb, tries=0):
        if cond():
            cb()
        elif tries > 2000:
            print('TIMEOUT', flush=True)
            a.destroy()
        else:
            a.after(200, lambda: poll(cond, cb, tries + 1))

    def step1():
        a.n_var.set('4000')
        a.hidden_var.set('128')
        a.mode_var.set('plain')
        a.lr_var.set('0.1')
        a.epochs_var.set('60')
        a.start_train()
        poll(lambda: a.target_info is not None and not a.busy, step2)

    def step2():
        a.nb.select(a.tab_train)
        shot('gui_train.png')
        a.start_attack()
        poll(lambda: a.attack_metrics is not None and not a.busy, step3)

    def step3():
        a.nb.select(a.tab_attack)
        shot('gui_attack.png')
        a.mode_var.set('dp')
        a.eps_var.set('2.0')
        a.clip_var.set('2.0')
        a.lr_var.set('0.25')
        a.epochs_var.set('40')
        a.start_compare()
        poll(lambda: len(a.compare_rows) == 2 and not a.busy, step4)

    def step4():
        a.nb.select(a.tab_compare)
        shot('gui_compare.png')
        a.nb.select(a.tab_budget)
        a._refresh_budget()
        shot('gui_budget.png')
        print('ALL DONE', flush=True)
        a.destroy()

    a.after(800, step1)
    a.after(360000, lambda: (print('WATCHDOG', flush=True), a.destroy()))
    a.mainloop()


if __name__ == '__main__':
    main()
