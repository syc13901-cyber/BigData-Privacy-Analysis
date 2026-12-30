# -*- coding: utf-8 -*-
"""
DPGuard：基于差分隐私 SGD 的隐私保护机器学习系统（桌面端）
=============================================================
界面功能：
  1. 训练目标模型（普通 SGD / 早停 / DP-SGD），实时显示精度与损失曲线；
  2. 训练影子模型并执行成员推断攻击（阈值攻击 + 逻辑回归攻击），
     给出 TPR/FPR、攻击优势、AUC 与低误报率下的 TPR；
  3. 计算 RDP 隐私预算，展示 ε-σ 曲线与各目标 ε 对应的噪声乘子；
  4. 普通模型与 DP 模型的一键对比，输出精度-隐私权衡图与结果表；
  5. 导出本次会话的完整结果（JSON）。

运行：python app.py
"""
import csv
import json
import os
import queue
import sys
import threading
import time
import traceback

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import numpy as np
import matplotlib

matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from dpguard import experiment as ex
from dpguard.attack import evaluate_attacks, fit_attacks
from dpguard.privacy import compute_epsilon, find_noise_multiplier

# ---------------------------------------------------------------- 外观参数
NAVY = '#10243E'
BLUE = '#1F6FEB'
RED = '#C0392B'
GREEN = '#1E8449'
GRAY = '#5A6B7B'
BG = '#EEF2F6'
CARD = '#FFFFFF'
FONT = 'Microsoft YaHei UI'

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['axes.edgecolor'] = '#B8C4D0'
plt.rcParams['axes.labelcolor'] = '#33414F'
plt.rcParams['xtick.color'] = '#33414F'
plt.rcParams['ytick.color'] = '#33414F'

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'MNIST')
RESULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')


def style_axes(ax, grid=True):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    if grid:
        ax.grid(True, color='#E3E9EF', linewidth=0.8)
        ax.set_axisbelow(True)


class DPGuardApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('DPGuard · 基于差分隐私 SGD 的隐私保护机器学习系统')
        self.geometry('1280x820')
        self.minsize(1100, 720)
        self.configure(bg=BG)

        self.data = None
        self.test = None
        self.data_n = None
        self.target = None
        self.target_info = None
        self.cfg_used = None
        self.attacks = None
        self.attack_metrics = None
        self.compare_rows = []
        self.busy = False
        self.q = queue.Queue()
        self._last_plot = 0.0
        self._shot_path = None

        self._init_style()
        self._build_header()
        self._build_body()
        self._build_status()
        self.after(100, self._poll)
        self.after(500, self._refresh_budget)

        self.log('就绪。选择参数后点击「训练目标模型」，再运行成员推断攻击。')
        self.log('提示：默认 4000 个训练样本，普通模型约 6 秒、DP 模型约 15 秒。')

    # ------------------------------------------------------------ 样式与布局
    def _init_style(self):
        s = ttk.Style(self)
        s.theme_use('clam')
        s.configure('.', font=(FONT, 10))
        s.configure('TNotebook', background=BG, borderwidth=0)
        s.configure('TNotebook.Tab', font=(FONT, 10), padding=(18, 9),
                    background='#DCE4EC', foreground=GRAY)
        s.map('TNotebook.Tab', background=[('selected', CARD)],
              foreground=[('selected', NAVY)])
        s.configure('Card.TFrame', background=CARD)
        s.configure('Card.TLabel', background=CARD, foreground='#33414F')
        s.configure('H.TLabel', background=CARD, foreground=NAVY, font=(FONT, 11, 'bold'))
        s.configure('Small.TLabel', background=CARD, foreground=GRAY, font=(FONT, 9))
        s.configure('TButton', font=(FONT, 10), padding=(8, 7))
        s.configure('Primary.TButton', background=BLUE, foreground='white',
                    font=(FONT, 10, 'bold'), padding=(10, 8), borderwidth=0)
        s.map('Primary.TButton', background=[('active', '#1857BC'), ('disabled', '#9DB8DD')])
        s.configure('Ghost.TButton', background='#E8EEF5', foreground=NAVY,
                    padding=(8, 7), borderwidth=0)
        s.map('Ghost.TButton', background=[('active', '#D6E2F0')])
        s.configure('TCombobox', padding=4)
        s.configure('TSpinbox', padding=4)
        s.configure('TCheckbutton', background=CARD, font=(FONT, 10))
        s.configure('TRadiobutton', background=CARD, font=(FONT, 10))
        s.configure('Treeview', font=(FONT, 9), rowheight=24,
                    background=CARD, fieldbackground=CARD)
        s.configure('Treeview.Heading', font=(FONT, 9, 'bold'),
                    background='#E8EEF5', foreground=NAVY)
        s.configure('TLabelframe', background=CARD, bordercolor='#D5DEE8')
        s.configure('TLabelframe.Label', background=CARD, foreground=NAVY,
                    font=(FONT, 10, 'bold'))

    def _build_header(self):
        head = tk.Frame(self, bg=NAVY, height=76)
        head.pack(fill='x')
        head.pack_propagate(False)
        left = tk.Frame(head, bg=NAVY)
        left.pack(side='left', padx=22, pady=12)
        tk.Label(left, text='DPGuard', bg=NAVY, fg='white',
                 font=(FONT, 22, 'bold')).pack(anchor='w')
        tk.Label(left, text='基于差分隐私 SGD 的隐私保护机器学习系统   |   成员推断攻击 · 可证明隐私 · 隐私-效用权衡',
                 bg=NAVY, fg='#B9CBE0', font=(FONT, 10)).pack(anchor='w')
        right = tk.Frame(head, bg=NAVY)
        right.pack(side='right', padx=22)
        tk.Label(right, text='MNIST · MLP · NumPy 手写实现', bg=NAVY, fg='#8FB0D6',
                 font=(FONT, 9)).pack(anchor='e')
        tk.Label(right, text='大数据分析及隐私保护 · 期末项目', bg=NAVY, fg='#8FB0D6',
                 font=(FONT, 9)).pack(anchor='e')

    def _build_body(self):
        body = tk.Frame(self, bg=BG)
        body.pack(fill='both', expand=True, padx=14, pady=12)
        self._build_sidebar(body)
        self._build_tabs(body)

    def _build_sidebar(self, parent):
        side = tk.Frame(parent, bg=CARD, width=318,
                        highlightbackground='#D5DEE8', highlightthickness=1)
        side.pack(side='left', fill='y', padx=(0, 12))
        side.pack_propagate(False)

        tk.Label(side, text='实验配置', bg=CARD, fg=NAVY,
                 font=(FONT, 13, 'bold')).pack(anchor='w', padx=16, pady=(14, 2))
        tk.Label(side, text='所有参数修改后需重新训练目标模型', bg=CARD, fg=GRAY,
                 font=(FONT, 9)).pack(anchor='w', padx=16, pady=(0, 8))

        form = tk.Frame(side, bg=CARD)
        form.pack(fill='x', padx=16)

        def row(label, widget_factory, hint=None):
            tk.Label(form, text=label, bg=CARD, fg='#33414F',
                     font=(FONT, 10)).pack(anchor='w', pady=(7, 2))
            w = widget_factory(form)
            w.pack(fill='x')
            if hint:
                tk.Label(form, text=hint, bg=CARD, fg='#8A99A8',
                         font=(FONT, 8)).pack(anchor='w', pady=(2, 0))
            return w

        self.n_var = tk.StringVar(value='4000')
        row('训练样本数 n', lambda p: ttk.Combobox(
            p, textvariable=self.n_var, values=['2000', '4000', '8000'],
            state='readonly'), '成员与非成员各 n 个，影子模型 4 个')

        self.hidden_var = tk.StringVar(value='128')
        row('隐藏层单元数', lambda p: ttk.Combobox(
            p, textvariable=self.hidden_var, values=['64', '128', '256'],
            state='readonly'))

        self.mode_var = tk.StringVar(value='plain')
        mode = tk.Frame(form, bg=CARD)
        mode.pack(fill='x', pady=(7, 0))
        ttk.Radiobutton(mode, text='普通 SGD', value='plain', variable=self.mode_var,
                        command=self._mode_changed).pack(side='left')
        ttk.Radiobutton(mode, text='早停', value='early', variable=self.mode_var,
                        command=self._mode_changed).pack(side='left', padx=(8, 0))
        ttk.Radiobutton(mode, text='DP-SGD', value='dp', variable=self.mode_var,
                        command=self._mode_changed).pack(side='left', padx=(8, 0))

        self.lr_var = tk.StringVar(value='0.1')
        self.epochs_var = tk.StringVar(value='60')
        line = tk.Frame(form, bg=CARD)
        line.pack(fill='x', pady=(7, 0))
        line.columnconfigure(0, weight=1)
        line.columnconfigure(1, weight=1)
        box = tk.Frame(line, bg=CARD)
        box.grid(row=0, column=0, sticky='ew', padx=(0, 6))
        tk.Label(box, text='学习率', bg=CARD, fg='#33414F', font=(FONT, 10)).pack(anchor='w')
        ttk.Entry(box, textvariable=self.lr_var).pack(fill='x')
        box2 = tk.Frame(line, bg=CARD)
        box2.grid(row=0, column=1, sticky='ew', padx=(6, 0))
        tk.Label(box2, text='训练轮数', bg=CARD, fg='#33414F', font=(FONT, 10)).pack(anchor='w')
        ttk.Entry(box2, textvariable=self.epochs_var).pack(fill='x')

        self.dp_box = tk.Frame(form, bg=CARD)
        self.dp_box.pack(fill='x')
        eps_line = tk.Frame(self.dp_box, bg=CARD)
        eps_line.pack(fill='x', pady=(7, 0))
        eps_line.columnconfigure(0, weight=1)
        eps_line.columnconfigure(1, weight=1)
        left = tk.Frame(eps_line, bg=CARD)
        left.grid(row=0, column=0, sticky='ew', padx=(0, 6))
        tk.Label(left, text='目标隐私预算 ε', bg=CARD, fg='#33414F',
                 font=(FONT, 10)).pack(anchor='w')
        self.eps_var = tk.StringVar(value='2.0')
        ttk.Combobox(left, textvariable=self.eps_var,
                     values=['0.5', '1.0', '2.0', '4.0', '8.0'],
                     state='readonly').pack(fill='x')
        right = tk.Frame(eps_line, bg=CARD)
        right.grid(row=0, column=1, sticky='ew', padx=(6, 0))
        tk.Label(right, text='裁剪阈值 C', bg=CARD, fg='#33414F',
                 font=(FONT, 10)).pack(anchor='w')
        self.clip_var = tk.StringVar(value='2.0')
        ttk.Entry(right, textvariable=self.clip_var).pack(fill='x')
        tk.Label(self.dp_box, text='δ = 1e-5，噪声 σ 由 RDP 矩估计反解', bg=CARD,
                 fg='#8A99A8', font=(FONT, 8)).pack(anchor='w', pady=(2, 0))
        self.dp_box.pack_forget()

        btns = tk.Frame(side, bg=CARD)
        btns.pack(fill='x', padx=16, pady=(14, 6))
        self.btn_train = ttk.Button(btns, text='① 训练目标模型', style='Primary.TButton',
                                    command=self.start_train)
        self.btn_train.pack(fill='x', pady=3)
        self.btn_attack = ttk.Button(btns, text='② 运行成员推断攻击', style='Ghost.TButton',
                                     command=self.start_attack)
        self.btn_attack.pack(fill='x', pady=3)
        self.btn_compare = ttk.Button(btns, text='③ 普通 vs DP 对比实验', style='Ghost.TButton',
                                      command=self.start_compare)
        self.btn_compare.pack(fill='x', pady=3)
        self.btn_export = ttk.Button(btns, text='导出结果 JSON', style='Ghost.TButton',
                                     command=self.export)
        self.btn_export.pack(fill='x', pady=3)

        tk.Label(side, text='最近状态', bg=CARD, fg=NAVY,
                 font=(FONT, 10, 'bold')).pack(anchor='w', padx=16, pady=(8, 2))
        self.log_label = tk.Label(side, text='就绪', bg=CARD, fg=GRAY, justify='left',
                                  anchor='w', wraplength=282, font=(FONT, 8))
        self.log_label.pack(fill='x', padx=16, pady=(0, 12))

    def _build_tabs(self, parent):
        self.nb = ttk.Notebook(parent)
        self.nb.pack(side='left', fill='both', expand=True)
        self.tab_train = ttk.Frame(self.nb, style='Card.TFrame')
        self.tab_attack = ttk.Frame(self.nb, style='Card.TFrame')
        self.tab_budget = ttk.Frame(self.nb, style='Card.TFrame')
        self.tab_compare = ttk.Frame(self.nb, style='Card.TFrame')
        self.nb.add(self.tab_train, text='  训练监控  ')
        self.nb.add(self.tab_attack, text='  成员推断  ')
        self.nb.add(self.tab_budget, text='  隐私预算  ')
        self.nb.add(self.tab_compare, text='  对比实验  ')

        self._build_train_tab()
        self._build_attack_tab()
        self._build_budget_tab()
        self._build_compare_tab()

    def _build_train_tab(self):
        top = tk.Frame(self.tab_train, bg=CARD)
        top.pack(fill='x', padx=18, pady=(14, 0))
        tk.Label(top, text='训练监控', bg=CARD, fg=NAVY,
                 font=(FONT, 13, 'bold')).pack(side='left')
        self.train_metric = tk.Label(top, text='尚未训练', bg=CARD, fg=GRAY,
                                     font=(FONT, 10))
        self.train_metric.pack(side='right')

        self.fig_train = plt.Figure(figsize=(6.6, 4.9), dpi=100, facecolor=CARD)
        self.ax_acc = self.fig_train.add_subplot(211)
        self.ax_loss = self.fig_train.add_subplot(212)
        for ax in (self.ax_acc, self.ax_loss):
            style_axes(ax)
        self.ax_acc.set_ylabel('准确率')
        self.ax_loss.set_ylabel('交叉熵损失')
        self.ax_loss.set_xlabel('训练轮数')
        self.canvas_train = FigureCanvasTkAgg(self.fig_train, master=self.tab_train)
        self.canvas_train.get_tk_widget().pack(fill='both', expand=True, padx=14, pady=10)
        self.fig_train.tight_layout()

        self.train_note = tk.Label(
            self.tab_train, bg=CARD, fg=GRAY, justify='left', anchor='w',
            font=(FONT, 9),
            text='说明：普通 SGD 每轮打乱后按批更新；DP-SGD 采用泊松采样，'
                 '对逐样本梯度裁剪后加入高斯噪声，并按 RDP 矩估计核算隐私预算。')
        self.train_note.pack(fill='x', padx=18, pady=(0, 12))

    def _build_attack_tab(self):
        top = tk.Frame(self.tab_attack, bg=CARD)
        top.pack(fill='x', padx=18, pady=(14, 0))
        tk.Label(top, text='成员推断攻击', bg=CARD, fg=NAVY,
                 font=(FONT, 13, 'bold')).pack(side='left')
        self.attack_metric = tk.Label(top, text='尚未运行攻击', bg=CARD, fg=GRAY,
                                      font=(FONT, 10))
        self.attack_metric.pack(side='right')

        self.fig_attack = plt.Figure(figsize=(6.6, 4.7), dpi=100, facecolor=CARD)
        self.ax_roc = self.fig_attack.add_subplot(121)
        self.ax_hist = self.fig_attack.add_subplot(122)
        style_axes(self.ax_roc)
        style_axes(self.ax_hist)
        self.ax_roc.set_xlabel('假阳性率 FPR')
        self.ax_roc.set_ylabel('真阳性率 TPR')
        self.ax_roc.set_title('攻击 ROC 曲线', fontsize=10)
        self.ax_hist.set_xlabel('真实类别置信度')
        self.ax_hist.set_ylabel('样本密度')
        self.ax_hist.set_title('成员 / 非成员置信度分布', fontsize=10)
        self.canvas_attack = FigureCanvasTkAgg(self.fig_attack, master=self.tab_attack)
        self.fig_attack.tight_layout()

        table_frame = tk.Frame(self.tab_attack, bg=CARD)
        table_frame.pack(side='bottom', fill='x', padx=18, pady=(0, 12))
        cols = ('attack', 'acc', 'tpr', 'fpr', 'adv', 'auc', 'tpr1')
        self.attack_table = ttk.Treeview(table_frame, columns=cols, show='headings', height=2)
        for c, t, w in [('attack', '攻击方法', 150), ('acc', '攻击准确率', 100),
                        ('tpr', 'TPR', 70), ('fpr', 'FPR', 70),
                        ('adv', '攻击优势', 90), ('auc', 'AUC', 80),
                        ('tpr1', 'TPR@1%FPR', 105)]:
            self.attack_table.heading(c, text=t)
            self.attack_table.column(c, width=w, anchor='center')
        self.attack_table.pack(fill='x')
        self.canvas_attack.get_tk_widget().pack(fill='both', expand=True, padx=14, pady=8)

    def _build_budget_tab(self):
        top = tk.Frame(self.tab_budget, bg=CARD)
        top.pack(fill='x', padx=18, pady=(14, 0))
        tk.Label(top, text='RDP 隐私预算', bg=CARD, fg=NAVY,
                 font=(FONT, 13, 'bold')).pack(side='left')
        self.budget_note = tk.Label(top, text='', bg=CARD, fg=GRAY, font=(FONT, 10))
        self.budget_note.pack(side='right')

        self.fig_budget = plt.Figure(figsize=(6.6, 3.9), dpi=100, facecolor=CARD)
        self.ax_budget = self.fig_budget.add_subplot(111)
        style_axes(self.ax_budget)
        self.ax_budget.set_xlabel('噪声乘子 σ')
        self.ax_budget.set_ylabel('隐私预算 ε')
        self.canvas_budget = FigureCanvasTkAgg(self.fig_budget, master=self.tab_budget)
        self.fig_budget.tight_layout()

        self.budget_table = ttk.Treeview(
            self.tab_budget, columns=('eps', 'sigma', 'actual', 'alpha', 'steps'),
            show='headings', height=5)
        for c, t, w in [('eps', '目标 ε', 100), ('sigma', '噪声乘子 σ', 130),
                        ('actual', '核算 ε', 100), ('alpha', '最优阶 α', 100),
                        ('steps', '训练步数', 100)]:
            self.budget_table.heading(c, text=t)
            self.budget_table.column(c, width=w, anchor='center')
        tk.Label(self.tab_budget, bg=CARD, fg=GRAY, justify='left', anchor='w',
                 font=(FONT, 9), wraplength=860,
                 text='ε 由 RDP 矩估计换算：ε = min_α [ steps·ε_RDP(α) + log(1/δ)/(α-1) ]。'
                      'σ 越大隐私越强、模型精度越低，曲线即隐私-效用权衡的理论边界。'
                 ).pack(side='bottom', fill='x', padx=18, pady=(0, 12))
        self.budget_table.pack(side='bottom', fill='x', padx=18, pady=(4, 8))
        self.canvas_budget.get_tk_widget().pack(fill='both', expand=True, padx=14, pady=(8, 16))

    def _build_compare_tab(self):
        top = tk.Frame(self.tab_compare, bg=CARD)
        top.pack(fill='x', padx=18, pady=(14, 0))
        tk.Label(top, text='普通模型 vs DP 模型', bg=CARD, fg=NAVY,
                 font=(FONT, 13, 'bold')).pack(side='left')
        self.compare_note = tk.Label(top, text='', bg=CARD, fg=GRAY, font=(FONT, 10))
        self.compare_note.pack(side='right')

        self.fig_compare = plt.Figure(figsize=(6.6, 3.9), dpi=100, facecolor=CARD)
        self.ax_cmp_acc = self.fig_compare.add_subplot(121)
        self.ax_cmp_adv = self.fig_compare.add_subplot(122)
        style_axes(self.ax_cmp_acc)
        style_axes(self.ax_cmp_adv)
        self.ax_cmp_acc.set_ylabel('测试准确率')
        self.ax_cmp_acc.set_title('分类效用', fontsize=10)
        self.ax_cmp_adv.set_ylabel('攻击优势 TPR-FPR')
        self.ax_cmp_adv.set_title('成员推断风险', fontsize=10)
        self.canvas_compare = FigureCanvasTkAgg(self.fig_compare, master=self.tab_compare)
        self.fig_compare.tight_layout()

        self.compare_table = ttk.Treeview(
            self.tab_compare,
            columns=('model', 'acc', 'adv', 'auc', 'tpr1', 'eps'),
            show='headings', height=2)
        for c, t, w in [('model', '模型', 150), ('acc', '测试准确率', 110),
                        ('adv', '攻击优势', 100), ('auc', '攻击 AUC', 100),
                        ('tpr1', 'TPR@1%FPR', 110), ('eps', '隐私预算 ε', 100)]:
            self.compare_table.heading(c, text=t)
            self.compare_table.column(c, width=w, anchor='center')
        self.compare_table.pack(side='bottom', fill='x', padx=18, pady=(0, 12))
        self.canvas_compare.get_tk_widget().pack(fill='both', expand=True, padx=14, pady=8)

    def _build_status(self):
        bar = tk.Frame(self, bg='#DCE4EC', height=30)
        bar.pack(fill='x', side='bottom')
        bar.pack_propagate(False)
        self.status = tk.Label(bar, text='就绪', bg='#DCE4EC', fg='#33414F',
                               font=(FONT, 9), anchor='w')
        self.status.pack(side='left', padx=14)
        self.progress = ttk.Progressbar(bar, mode='determinate', length=260)
        self.progress.pack(side='right', padx=14, pady=5)

    # ------------------------------------------------------------ 小工具
    def log(self, msg):
        self.log_label.configure(text='[%s] %s' % (time.strftime('%H:%M:%S'), msg))

    def set_status(self, msg, frac=None):
        self.status.configure(text=msg)
        if frac is None:
            self.progress.configure(mode='indeterminate')
            self.progress.start(12)
        else:
            self.progress.stop()
            self.progress.configure(mode='determinate', value=max(0, min(100, frac)))

    def _mode_changed(self):
        kind = self.mode_var.get()
        if kind == 'dp':
            self.dp_box.pack(fill='x')
            self.lr_var.set('0.25')
            self.epochs_var.set('40')
        else:
            self.dp_box.pack_forget()
            self.lr_var.set('0.1')
            self.epochs_var.set('60')

    def _cfg(self):
        return dict(n=int(self.n_var.get()), hidden=int(self.hidden_var.get()),
                    kind=self.mode_var.get(), lr=float(self.lr_var.get()),
                    epochs=int(self.epochs_var.get()), eps=float(self.eps_var.get()),
                    clip=float(self.clip_var.get()))

    def _set_busy(self, busy):
        self.busy = busy
        state = 'disabled' if busy else 'normal'
        for b in (self.btn_train, self.btn_attack, self.btn_compare, self.btn_export):
            b.configure(state=state)
        self.configure(cursor='watch' if busy else '')

    def _ensure_data(self, n):
        if self.data is None or self.data_n != n:
            self.q.put(('log', '加载 MNIST 并划分成员/非成员/影子数据集（n=%d）…' % n))
            self.data, self.test = ex.load_data(DATA_DIR, n=n)
            self.data_n = n
            self.target = None
            self.target_info = None
            self.attacks = None
            self.q.put(('log', '数据就绪：目标训练 %d，成员 %d，非成员 %d，影子模型 4 个。'
                        % (len(self.data['target_train'][1]), len(self.data['target_train'][1]),
                           len(self.data['target_out'][1]))))

    def _thread(self, fn):
        def run():
            try:
                fn()
            except Exception:
                self.q.put(('error', traceback.format_exc()))
        threading.Thread(target=run, daemon=True).start()

    def _poll(self):
        try:
            while True:
                msg = self.q.get_nowait()
                kind = msg[0]
                if kind == 'log':
                    self.log(msg[1])
                elif kind == 'stage':
                    self.set_status(msg[1], msg[2] if len(msg) > 2 else None)
                elif kind == 'epoch':
                    self._on_epoch(msg[1])
                elif kind == 'target_done':
                    self._on_target_done(msg[1], msg[2])
                elif kind == 'shadow':
                    self.set_status('训练影子模型 %d/4 …' % (msg[1] + 1))
                    self.attack_metric.configure(text='正在训练影子模型 %d/4…' % (msg[1] + 1))
                elif kind == 'attack_done':
                    self._on_attack_done(msg[1], msg[2], msg[3])
                elif kind == 'compare_done':
                    self._on_compare_done(msg[1])
                elif kind == 'error':
                    self.log('错误：' + msg[1].splitlines()[-1])
                    messagebox.showerror('运行出错', msg[1])
                    self._finish()
        except queue.Empty:
            pass
        self.after(100, self._poll)

    def _finish(self):
        self._set_busy(False)
        self.progress.stop()
        self.progress.configure(mode='determinate', value=0)
        self.status.configure(text='就绪')

    # ------------------------------------------------------------ 训练
    def start_train(self):
        if self.busy:
            return
        cfg = self._cfg()
        self._set_busy(True)
        self.nb.select(self.tab_train)
        self._set_train_axes(cfg)
        self.train_metric.configure(text='训练中…')
        self._epoch_data = {'train_acc': [], 'train_loss': [], 'val_acc': [], 'val_loss': []}
        self.cfg_used = dict(cfg)

        def job():
            self._ensure_data(cfg['n'])
            self.q.put(('stage', '加载数据完成，开始训练…', 2))
            budget = None
            if cfg['kind'] == 'dp':
                budget = ex.dp_budget(cfg['n'], cfg['eps'], epochs=cfg['epochs'], lot=250)
                self.q.put(('log', 'DP-SGD：ε=%.2f → σ=%.3f，q=%.4f，%d 步'
                            % (cfg['eps'], budget['sigma'], budget['q'], budget['steps'])))
                fn = ex.make_train_fn('dp', sigma=budget['sigma'], clip=cfg['clip'],
                                      lr=cfg['lr'], hidden=cfg['hidden'],
                                      epochs=cfg['epochs'], batch=250,
                                      on_epoch=lambda rec: self.q.put(('epoch', rec)))
            else:
                fn = ex.make_train_fn(cfg['kind'], lr=cfg['lr'], hidden=cfg['hidden'],
                                      epochs=cfg['epochs'],
                                      on_epoch=lambda rec: self.q.put(('epoch', rec)))
            x, y = self.data['target_train']
            model = fn(x, y, 0)
            acc = model.accuracy(*self.test)
            loss = model.metrics(*self.test)[1]
            info = dict(kind=cfg['kind'], eps=cfg['eps'] if budget else None,
                        sigma=budget['sigma'] if budget else None,
                        alpha=budget['alpha'] if budget else None,
                        test_acc=acc, test_loss=loss, params=cfg,
                        history=model.history)
            self.q.put(('target_done', model, info))

        self._thread(job)

    def _set_train_axes(self, cfg):
        self.ax_acc.clear()
        self.ax_loss.clear()
        style_axes(self.ax_acc)
        style_axes(self.ax_loss)
        self.ax_acc.set_ylabel('准确率')
        self.ax_loss.set_ylabel('交叉熵损失')
        self.ax_loss.set_xlabel('训练轮数')
        mode = {'plain': '普通 SGD', 'early': '早停', 'dp': 'DP-SGD'}[cfg['kind']]
        self.ax_acc.set_title('%s（n=%d, hidden=%d, lr=%g）'
                              % (mode, cfg['n'], cfg['hidden'], cfg['lr']), fontsize=10)
        self.canvas_train.draw_idle()

    def _on_epoch(self, rec):
        d = self._epoch_data
        d['train_acc'].append(rec['train_acc'])
        d['train_loss'].append(rec['train_loss'])
        if rec.get('val_acc') is not None:
            d['val_acc'].append(rec['val_acc'])
            d['val_loss'].append(rec['val_loss'])
        if time.time() - self._last_plot < 0.6 and rec['epoch'] < 5:
            return
        self._last_plot = time.time()
        self._redraw_train(rec['epoch'])

    def _redraw_train(self, epoch):
        d = self._epoch_data
        xs = np.arange(1, len(d['train_acc']) + 1)
        self.ax_acc.clear()
        self.ax_loss.clear()
        style_axes(self.ax_acc)
        style_axes(self.ax_loss)
        self.ax_acc.plot(xs, d['train_acc'], color=BLUE, lw=1.8, label='训练准确率')
        if d['val_acc']:
            self.ax_acc.plot(xs, d['val_acc'], color=GREEN, lw=1.8, label='验证准确率')
        self.ax_acc.set_ylim(0, 1.02)
        self.ax_acc.set_ylabel('准确率')
        self.ax_acc.legend(loc='lower right', fontsize=8, frameon=False)
        self.ax_loss.plot(xs, d['train_loss'], color=RED, lw=1.8, label='训练损失')
        if d['val_loss']:
            self.ax_loss.plot(xs, d['val_loss'], color=GREEN, lw=1.8, label='验证损失')
        self.ax_loss.set_ylabel('交叉熵损失')
        self.ax_loss.set_xlabel('训练轮数')
        self.ax_loss.legend(loc='upper right', fontsize=8, frameon=False)
        self.fig_train.tight_layout()
        self.canvas_train.draw_idle()
        self.set_status('训练中：第 %d 轮' % epoch, 100.0 * epoch / max(1, self.cfg_used['epochs']))

    def _on_target_done(self, model, info):
        self.target = model
        self.target_info = info
        self.attacks = None
        self._redraw_train(len(info['history']))
        eps = info['eps']
        extra = '' if eps is None else '，σ=%.3f，ε=%.3f' % (info['sigma'], eps)
        self.train_metric.configure(
            text='测试准确率 %.2f%%   |   测试损失 %.4f%s'
                 % (100 * info['test_acc'], info['test_loss'], extra))
        self.log('目标模型训练完成：测试准确率 %.2f%%%s' % (100 * info['test_acc'], extra))
        self.set_status('目标模型训练完成', 100)
        self._finish()
        self._refresh_budget()

    # ------------------------------------------------------------ 攻击
    def start_attack(self):
        if self.busy:
            return
        if self.target is None:
            messagebox.showinfo('提示', '请先训练目标模型。')
            return
        cfg = self.cfg_used
        self._set_busy(True)
        self.nb.select(self.tab_attack)
        self.attack_metric.configure(text='正在训练影子模型…')
        for row in self.attack_table.get_children():
            self.attack_table.delete(row)
        self.ax_roc.clear()
        self.ax_hist.clear()
        style_axes(self.ax_roc)
        style_axes(self.ax_hist)
        self.ax_roc.text(0.5, 0.5, '影子模型训练中…', ha='center', va='center',
                         fontsize=14, color='#5A6B7B', transform=self.ax_roc.transAxes)
        self.ax_hist.text(0.5, 0.5, '等待攻击结果…', ha='center', va='center',
                          fontsize=14, color='#5A6B7B', transform=self.ax_hist.transAxes)
        self.canvas_attack.draw_idle()

        def job():
            self.q.put(('stage', '训练影子模型并拟合攻击…', 5))
            if cfg['kind'] == 'dp':
                budget = ex.dp_budget(cfg['n'], cfg['eps'], epochs=cfg['epochs'], lot=250)
                fn = ex.make_train_fn('dp', sigma=budget['sigma'], clip=cfg['clip'],
                                      lr=cfg['lr'], hidden=cfg['hidden'],
                                      epochs=cfg['epochs'], batch=250)
            else:
                fn = ex.make_train_fn(cfg['kind'], lr=cfg['lr'], hidden=cfg['hidden'],
                                      epochs=cfg['epochs'])
            attacks = fit_attacks(fn, self.data, seed=0,
                                  on_shadow=lambda k: self.q.put(('shadow', k)))
            self.q.put(('stage', '在目标模型上评估攻击…', 92))
            x, y = self.data['target_train']
            if cfg['kind'] == 'early':
                xm, ym = x[len(y) // 10:], y[len(y) // 10:]
            else:
                xm, ym = x, y
            xn, yn = self.data['target_out']
            xn, yn = xn[:len(xm)], yn[:len(xm)]
            metrics = evaluate_attacks(attacks, self.target, xm, ym, xn, yn)
            scores = ex.score_membership(attacks, self.target, xm, ym, xn, yn)
            self.q.put(('attack_done', attacks, metrics, scores))

        self._thread(job)

    def _on_attack_done(self, attacks, metrics, scores):
        self.attacks = attacks
        self.attack_metrics = metrics
        a = metrics['threshold']
        self.attack_metric.configure(
            text='阈值攻击优势 %.1f%%   |   AUC %.3f   |   TPR@1%%FPR %.1f%%'
                 % (100 * a['advantage'], a['auc'], 100 * a['tpr1']))
        for row in self.attack_table.get_children():
            self.attack_table.delete(row)
        for name, m in metrics.items():
            self.attack_table.insert('', 'end', values=(
                '阈值攻击' if name == 'threshold' else '逻辑回归攻击',
                '%.3f' % m['acc'], '%.3f' % m['tpr'], '%.3f' % m['fpr'],
                '%.3f' % m['advantage'], '%.3f' % m['auc'], '%.3f' % m['tpr1']))

        self.ax_roc.clear()
        self.ax_hist.clear()
        style_axes(self.ax_roc)
        style_axes(self.ax_hist)
        for key, color, label in [('threshold', BLUE, '阈值攻击'), ('logistic', RED, 'LR 攻击')]:
            sm, sn = scores[key]
            pts = np.linspace(0, 1, 201)
            tprs = [np.mean(sm > np.quantile(sn, 1 - f)) for f in pts]
            self.ax_roc.plot(pts, tprs, color=color, lw=1.8,
                             label='%s (AUC=%.3f)' % (label, metrics[key]['auc']))
        self.ax_roc.plot([0, 1], [0, 1], '--', color='#9AA8B5', lw=1, label='随机猜测')
        self.ax_roc.set_xlabel('假阳性率 FPR')
        self.ax_roc.set_ylabel('真阳性率 TPR')
        self.ax_roc.set_title('攻击 ROC 曲线', fontsize=10)
        self.ax_roc.legend(loc='lower right', fontsize=8, frameon=False)

        sm, sn = scores['threshold']
        self.ax_hist.hist(sm, bins=40, density=True, alpha=0.55, color=RED,
                          label='成员（训练集）', range=(0, 1))
        self.ax_hist.hist(sn, bins=40, density=True, alpha=0.55, color=BLUE,
                          label='非成员（留出集）', range=(0, 1))
        self.ax_hist.set_xlabel('真实类别置信度')
        self.ax_hist.set_ylabel('样本密度')
        self.ax_hist.set_title('成员 / 非成员置信度分布', fontsize=10)
        self.ax_hist.legend(loc='upper left', fontsize=8, frameon=False)
        self.fig_attack.tight_layout()
        self.canvas_attack.draw_idle()

        self.log('成员推断完成：阈值攻击 acc=%.3f，优势=%.3f，AUC=%.3f，TPR@1%%FPR=%.3f'
                 % (a['acc'], a['advantage'], a['auc'], a['tpr1']))
        self.set_status('成员推断攻击完成', 100)
        self._finish()
        self.nb.select(self.tab_attack)

    # ------------------------------------------------------------ 对比
    def start_compare(self):
        if self.busy:
            return
        cfg = self._cfg()
        self._set_busy(True)
        self.compare_rows = []

        def job():
            self._ensure_data(cfg['n'])
            runs = [('普通模型', 'plain', None),
                    ('DP-SGD (ε=%.1f)' % cfg['eps'], 'dp', cfg['eps'])]
            for i, (label, kind, eps) in enumerate(runs):
                self.q.put(('stage', '对比实验 %d/2：训练 %s 及其影子模型…' % (i + 1, label), 6 + 46 * i))
                row = ex.run_one(kind, self.data, self.test, eps=eps, hidden=cfg['hidden'],
                                 epochs=cfg['epochs'], batch=(250 if kind == 'dp' else 128),
                                 dp_params=dict(clip=cfg['clip'], lr=cfg['lr']) if kind == 'dp' else None,
                                 progress=lambda m, i=i: self.q.put(('stage', m, 6 + 46 * i)),
                                 on_shadow=lambda k: self.q.put(('stage', '影子模型 %d/4…' % (k + 1), None)))
                self.compare_rows.append(dict(label=label, **row))
                self.q.put(('log', '%s：测试准确率 %.2f%%，攻击优势 %.3f，AUC %.3f'
                            % (label, 100 * row['test_acc'],
                               100 * row['attacks']['threshold']['advantage'],
                               row['attacks']['threshold']['auc'])))
            self.q.put(('compare_done', self.compare_rows))

        self._thread(job)

    def _on_compare_done(self, rows):
        self.ax_cmp_acc.clear()
        self.ax_cmp_adv.clear()
        style_axes(self.ax_cmp_acc)
        style_axes(self.ax_cmp_adv)
        labels = [r['label'] for r in rows]
        accs = [100 * r['test_acc'] for r in rows]
        advs = [100 * r['attacks']['threshold']['advantage'] for r in rows]
        colors = [RED, BLUE]
        self.ax_cmp_acc.bar(labels, accs, color=colors, width=0.5)
        self.ax_cmp_acc.set_ylim(0, 100)
        self.ax_cmp_acc.set_ylabel('测试准确率 (%)')
        self.ax_cmp_acc.set_title('分类效用', fontsize=10)
        for i, v in enumerate(accs):
            self.ax_cmp_acc.text(i, v + 1, '%.1f%%' % v, ha='center', fontsize=9)
        self.ax_cmp_adv.bar(labels, advs, color=colors, width=0.5)
        self.ax_cmp_adv.set_ylabel('攻击优势 (百分点)')
        self.ax_cmp_adv.set_title('成员推断风险', fontsize=10)
        for i, v in enumerate(advs):
            self.ax_cmp_adv.text(i, v + 0.15, '%.1f' % v, ha='center', fontsize=9)
        self.fig_compare.tight_layout()
        self.canvas_compare.draw_idle()

        for row in self.compare_table.get_children():
            self.compare_table.delete(row)
        for r in rows:
            a = r['attacks']['threshold']
            self.compare_table.insert('', 'end', values=(
                r['label'], '%.2f%%' % (100 * r['test_acc']), '%.3f' % a['advantage'],
                '%.3f' % a['auc'], '%.3f' % a['tpr1'],
                '∞' if r['eps'] is None else '%.1f' % r['eps']))

        plain, dp = rows[0], rows[1]
        cut = 100 * (1 - dp['attacks']['threshold']['advantage'] /
                     max(1e-9, plain['attacks']['threshold']['advantage']))
        self.compare_note.configure(
            text='DP 使攻击优势下降 %.0f%%，测试精度变化 %.1f 个百分点'
                 % (cut, 100 * (dp['test_acc'] - plain['test_acc'])))
        self.log('对比完成：攻击优势下降 %.1f%%。' % cut)
        self.set_status('对比实验完成', 100)
        self._finish()
        self.nb.select(self.tab_compare)

    # ------------------------------------------------------------ 隐私预算
    def _refresh_budget(self):
        try:
            cfg = self._cfg()
        except Exception:
            return
        n = cfg['n']
        epochs = cfg['epochs']
        lot = 250 if cfg['kind'] == 'dp' else 250
        q = lot / n
        steps = int(round(epochs * n / lot))
        self.budget_note.configure(text='q = %.4f，steps = %d，δ = 1e-5' % (q, steps))
        alphas = np.unique(np.round(np.logspace(np.log10(2), np.log10(1024), 48)).astype(int))
        grid = np.linspace(0.3, 8.0, 28)
        eps = [compute_epsilon(q, s, steps, alphas=alphas)[0] for s in grid]
        self.ax_budget.clear()
        style_axes(self.ax_budget)
        self.ax_budget.plot(grid, eps, color=BLUE, lw=2)
        for target in (0.5, 1, 2, 4, 8):
            self.ax_budget.axhline(target, color='#D5DEE8', lw=0.7, zorder=0)
        self.ax_budget.set_xlabel('噪声乘子 σ')
        self.ax_budget.set_ylabel('隐私预算 ε')
        self.ax_budget.set_ylim(0, 12)
        self.fig_budget.tight_layout()
        self.fig_budget.subplots_adjust(bottom=0.24)
        self.canvas_budget.draw_idle()

        for row in self.budget_table.get_children():
            self.budget_table.delete(row)
        for target in (0.5, 1, 2, 4, 8):
            s = find_noise_multiplier(q, steps, target, tol=5e-3, alphas=alphas)
            e, a = compute_epsilon(q, s, steps, alphas=alphas)
            self.budget_table.insert('', 'end', values=(
                '%.1f' % target, '%.3f' % s, '%.3f' % e, '%d' % a, '%d' % steps))

    # ------------------------------------------------------------ 导出
    def export(self):
        if self.target_info is None and not self.compare_rows:
            messagebox.showinfo('提示', '当前没有可导出的结果。')
            return
        os.makedirs(RESULT_DIR, exist_ok=True)
        path = filedialog.asksaveasfilename(
            initialdir=RESULT_DIR, defaultextension='.json',
            initialfile='dpguard_session.json',
            filetypes=[('JSON 文件', '*.json')])
        if not path:
            return
        payload = dict(target=self.target_info, attacks=self.attack_metrics,
                       compare=self.compare_rows)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        self.log('结果已导出：' + path)
        messagebox.showinfo('导出成功', path)


def main():
    if sys.platform == 'win32':
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    app = DPGuardApp()
    if '--smoke' in sys.argv:
        app.after(800, app.destroy)
    app.mainloop()


if __name__ == '__main__':
    main()
