# -*- coding: utf-8 -*-
"""生成 8 分钟课程项目汇报 PPT（16:9，可编辑）"""
import os

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'ppt', 'assets')
RES = os.path.join(ROOT, 'results')
OUT = os.path.join(ROOT, 'ppt', 'DPGuard-8分钟汇报.pptx')
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# ---------------- design tokens
W, H = 13.333, 7.5
M = 0.62
NAVY = RGBColor(0x0B, 0x1B, 0x2B)
INK = RGBColor(0x15, 0x20, 0x2B)
MUTED = RGBColor(0x5D, 0x6B, 0x7A)
LINE = RGBColor(0xDC, 0xE3, 0xEA)
BG = RGBColor(0xF7, 0xF8, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLUE = RGBColor(0x1F, 0x6F, 0xEB)
TEAL = RGBColor(0x0E, 0x9F, 0x8A)
RED = RGBColor(0xC0, 0x39, 0x2B)
AMBER = RGBColor(0xD6, 0x89, 0x10)
PALE_BLUE = RGBColor(0xEE, 0xF4, 0xFF)
PALE_TEAL = RGBColor(0xE8, 0xF5, 0xF2)
PALE_RED = RGBColor(0xFB, 0xED, 0xEC)
PALE_GRAY = RGBColor(0xF0, 0xF3, 0xF6)

FONT = 'Microsoft YaHei'
MONO = 'Consolas'

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)


# ---------------- helpers
def new_slide(bg=BG):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def text(s, x, y, w, h, value, size=14, color=INK, bold=False, font=FONT,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line=1.08, space=0,
         italic=False):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line
    p.space_after = Pt(space)
    r = p.add_run()
    r.text = value
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.name = font
    r.font.color.rgb = color
    return box


def rich(s, x, y, w, h, items, line=1.12, anchor=MSO_ANCHOR.TOP):
    """items: [(text,size,color,bold,space_before,space_after)]"""
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    first = True
    for item in items:
        val, size, color, bold = item[:4]
        before = item[4] if len(item) > 4 else 0
        after = item[5] if len(item) > 5 else 0
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.line_spacing = line
        p.space_before = Pt(before)
        p.space_after = Pt(after)
        r = p.add_run()
        r.text = val
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = FONT
        r.font.color.rgb = color
    return box


def rect(s, x, y, w, h, fill=WHITE, line_color=LINE, line_w=1.0, radius=0.08,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    shp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line_color is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_w)
    shp.shadow.inherit = False
    style = shp._element.find(qn('p:style'))
    if style is not None:
        shp._element.remove(style)
    try:
        shp.adjustments[0] = radius
    except Exception:
        pass
    return shp


def shape_text(shp, title, detail='', title_size=13, detail_size=9,
               color=INK, detail_color=MUTED, bold=True):
    tf = shp.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 1.0
    r = p.add_run()
    r.text = title
    r.font.size = Pt(title_size)
    r.font.bold = bold
    r.font.name = FONT
    r.font.color.rgb = color
    if detail:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(2)
        p2.line_spacing = 1.0
        r2 = p2.add_run()
        r2.text = detail
        r2.font.size = Pt(detail_size)
        r2.font.name = FONT
        r2.font.color.rgb = detail_color


def arrow(s, x1, y1, x2, y2, color=MUTED, width=1.6):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                               Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    tail = parse_xml('<a:tailEnd xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                     'type="triangle" w="med" len="med"/>')
    ln.append(tail)
    return c


def pic(s, path, x, y, w=None, h=None):
    iw, ih = Image.open(path).size
    if w is not None and h is None:
        h = w * ih / iw
    if h is not None and w is None:
        w = h * iw / ih
    s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    return w, h


def header(s, eyebrow, title, size=26):
    rect(s, M, 0.40, 0.055, 0.20, fill=TEAL, line_color=None, radius=0)
    text(s, M + 0.16, 0.38, 8.5, 0.28, eyebrow, 10.5, TEAL, True)
    text(s, M, 0.66, W - 2 * M, 0.95, title, size, NAVY, True, line=1.0)


def footer(s, n, note='大数据分析及隐私保护 · 期末项目'):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(M), Inches(7.04),
                               Inches(W - M), Inches(7.04))
    c.line.color.rgb = LINE
    c.line.width = Pt(0.8)
    text(s, M, 7.10, 8.0, 0.22, note, 8.2, MUTED)
    text(s, W - M - 0.8, 7.08, 0.8, 0.24, '%02d' % n, 9, MUTED, True,
         align=PP_ALIGN.RIGHT)


def strip(s, x, y, w, h, value, fill=PALE_BLUE, color=INK, size=11.5,
          bold=False, accent=None):
    rect(s, x, y, w, h, fill=fill, line_color=None, radius=0.04)
    if accent is not None:
        rect(s, x, y, 0.06, h, fill=accent, line_color=None, radius=0)
    text(s, x + 0.18, y + 0.02, w - 0.3, h - 0.04, value, size, color, bold,
         anchor=MSO_ANCHOR.MIDDLE)


def notes(s, value):
    s.notes_slide.notes_text_frame.text = value


# ================================================================ 01 封面
s = new_slide(NAVY)
pic(s, os.path.join(ASSETS, 'cover_bg.png'), 0, 0, W, H)
text(s, 0.78, 0.72, 7.0, 0.28, '大数据分析及隐私保护 · 期末项目', 11, RGBColor(0x7F, 0xB3, 0xC8), True)
text(s, 0.78, 1.40, 7.3, 0.62, '基于差分隐私 SGD 的', 26, RGBColor(0xD7, 0xE3, 0xEE), False)
text(s, 0.78, 2.00, 7.4, 0.78, '隐私保护机器学习系统', 40, WHITE, True)
text(s, 0.78, 2.98, 7.2, 0.40, '从成员推断攻击到可证明防护', 19, RGBColor(0x7F, 0xE0, 0xD4), False)
rect(s, 0.80, 3.58, 1.55, 0.035, fill=RGBColor(0x2E, 0x8C, 0x9E), line_color=None, radius=0)
text(s, 0.78, 3.90, 6.5, 0.85,
     '模型会记住训练数据。\n我们让这种泄露可见、可度量、可证明地降低。',
     14, RGBColor(0xB9, 0xC9, 0xD8), False, line=1.45)
text(s, 0.78, 5.82, 6.0, 0.30, '陈思妍 · 2023141420127', 13, WHITE, True)
text(s, 0.78, 6.18, 6.4, 0.28, '网络空间安全学院 · 指导教师 杨进', 10.5, RGBColor(0x8F, 0xA6, 0xB8))
text(s, 10.9, 6.18, 1.7, 0.28, '2026 年 12 月', 10.5, RGBColor(0x8F, 0xA6, 0xB8), align=PP_ALIGN.RIGHT)
notes(s, '开场（15 秒）：各位老师好，我是网络空间安全学院的陈思妍。我的期末项目是“基于差分隐私 SGD 的隐私保护机器学习系统”，'
         '核心工作是把成员推断攻击、DP-SGD 防护和 RDP 隐私预算放进同一个桌面程序里。')

# ================================================================ 02 问题
s = new_slide()
header(s, '01 / 问题', '模型会记住训练数据，置信度差异暴露了“谁在训练集里”', 25)

rect(s, 0.62, 2.15, 1.55, 0.95, fill=WHITE)
shape_text(s.shapes[-1], '输入 x', '28×28 图像', 14, 9)
arrow(s, 2.19, 2.62, 2.58, 2.62)
rect(s, 2.62, 2.00, 1.78, 1.25, fill=PALE_BLUE, line_color=BLUE, line_w=1.2)
shape_text(s.shapes[-1], '模型 M', '784-128-10', 15, 9, BLUE, MUTED)
arrow(s, 4.43, 2.62, 4.82, 2.62)
rect(s, 4.85, 2.15, 1.60, 0.95, fill=WHITE)
shape_text(s.shapes[-1], '输出 p(y|x)', 'softmax 置信度', 14, 9)

text(s, 6.90, 1.62, 2.9, 0.28, '同一模型的两类查询', 10, MUTED, True)
text(s, 6.90, 1.98, 1.2, 0.26, '训练成员', 10.5, RED, True)
rect(s, 7.95, 2.04, 3.15, 0.22, fill=RGBColor(0xEA, 0xEE, 0xF2), line_color=None, radius=0.05)
rect(s, 7.95, 2.04, 3.15 * 0.98, 0.22, fill=RED, line_color=None, radius=0.05)
text(s, 11.18, 1.94, 0.8, 0.3, '0.98', 14, RED, True, font=MONO)
text(s, 6.90, 2.66, 1.2, 0.26, '非成员', 10.5, MUTED, True)
rect(s, 7.95, 2.72, 3.15, 0.22, fill=RGBColor(0xEA, 0xEE, 0xF2), line_color=None, radius=0.05)
rect(s, 7.95, 2.72, 3.15 * 0.71, 0.22, fill=RGBColor(0x8F, 0xA3, 0xB5), line_color=None, radius=0.05)
text(s, 11.18, 2.62, 0.8, 0.3, '0.71', 14, MUTED, True, font=MONO)

text(s, 6.90, 3.35, 5.7, 0.75,
     '同一模型、同一输入，置信度差异就是\n判断“是否参与训练”的侧信道。',
     15, NAVY, True, line=1.35)
text(s, 6.90, 4.30, 5.5, 0.60,
     '成员推断攻击（Membership Inference）：\n给定一条记录与模型输出，判断它是否在训练集中。',
     10.5, MUTED, False, line=1.35)
text(s, 0.62, 3.58, 5.4, 0.62,
     '置信度、损失、预测正确率\n都会留下成员痕迹。',
     12.5, NAVY, True, line=1.35)
strip(s, 0.62, 5.92, 12.09, 0.58,
      '攻击优势 = TPR − FPR：数值越高，模型对训练集的泄露越严重。',
      fill=PALE_RED, color=RED, size=12, bold=True, accent=RED)
footer(s, 2)
notes(s, '问题（40 秒）：模型在训练集上往往更“自信”。同一条记录，如果它在训练集里，模型给它的真实类别置信度会更高。'
         '把成员和非成员的置信度排序，攻击者就能判断某条记录是否参与过训练。这就是成员推断攻击。'
         '我们用攻击优势 TPR−FPR 来量化这种泄露。')

# ================================================================ 03 缺口/贡献
s = new_slide()
header(s, '01 / 缺口与贡献', '训练侧与评估侧各自成熟，缺的是把三者串起来的系统', 26)

rect(s, 0.62, 1.62, 5.75, 0.55, fill=PALE_GRAY, line_color=None, radius=0.05)
text(s, 0.82, 1.70, 5.4, 0.38, '训练侧：DP-SGD / Opacus / TensorFlow Privacy', 11, MUTED, True)
rect(s, 6.95, 1.62, 5.75, 0.55, fill=PALE_GRAY, line_color=None, radius=0.05)
text(s, 7.15, 1.70, 5.4, 0.38, '评估侧：影子模型 / 成员推断攻击', 11, MUTED, True)
text(s, 5.42, 2.35, 2.4, 0.3, '本项目：DPGuard', 11, TEAL, True, align=PP_ALIGN.CENTER)

rows = [
    ('01', '可复现的攻击', '4 个影子模型 + 阈值 / 逻辑回归双攻击器，输出 TPR、FPR、攻击优势、AUC'),
    ('02', '可证明的防护', 'NumPy 手写 DP-SGD：逐样本裁剪 + 高斯噪声；RDP 矩估计把噪声换算成 ε'),
    ('03', '可交互的系统', '训练监控、成员推断、隐私预算、对比实验与 JSON 导出集中在桌面程序'),
]
for i, (num, claim, detail) in enumerate(rows):
    y = 3.05 + i * 1.02
    text(s, 0.62, y - 0.06, 0.75, 0.50, num, 20, TEAL, True, font=MONO)
    text(s, 1.45, y - 0.04, 3.0, 0.36, claim, 16, NAVY, True)
    text(s, 4.55, y - 0.02, 7.9, 0.38, detail, 11.2, MUTED, False)
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.62), Inches(y + 0.56),
                               Inches(12.71), Inches(y + 0.56))
    c.line.color.rgb = LINE
    c.line.width = Pt(0.7)
strip(s, 0.62, 6.42, 12.09, 0.48,
      '目标：让隐私风险可见、可度量，让防护强度可调、可证明。',
      fill=PALE_TEAL, color=TEAL, size=11.5, bold=True, accent=TEAL)
footer(s, 3)
notes(s, '缺口与贡献（35 秒）：训练侧已经有成熟的 DP-SGD 工具，评估侧也有成员推断的文献，但两者常常是分开的。'
         '我做的事情是把三件事做成一个闭环：可复现的攻击、可证明的防护、可交互的系统。')

# ================================================================ 04 系统总览
s = new_slide()
header(s, '02 / 系统', 'DPGuard：一个桌面程序完成训练、攻击、预算与对比', 26)
pic(s, os.path.join(RES, 'screenshots', 'gui_train.png'), 5.05, 1.52, 7.55)
rect(s, 5.05, 1.52, 7.55, 4.84, fill=None, line_color=LINE, line_w=0.8)
text(s, 5.05, 6.40, 7.55, 0.22, '程序真实运行截图：训练监控页（普通 SGD，n=4000）', 8, MUTED)

items = [
    ('配置', '训练样本、隐藏层、学习率、ε 与裁剪阈值'),
    ('监控', '训练 / 验证准确率与损失曲线实时更新'),
    ('评估', 'TPR、FPR、优势、AUC 与 ROC 曲线'),
    ('对比', '普通 vs DP 一键对比，结果导出 JSON'),
]
for i, (k, v) in enumerate(items):
    y = 1.60 + i * 1.18
    rect(s, 0.62, y + 0.03, 0.07, 0.32, fill=TEAL, line_color=None, radius=0)
    text(s, 0.84, y - 0.04, 0.9, 0.32, k, 12.5, TEAL, True)
    text(s, 1.72, y - 0.04, 3.05, 0.70, v, 10.8, MUTED, False, line=1.3)
strip(s, 0.62, 6.55, 12.09, 0.34,
      'NumPy 手写 MLP 与 DP-SGD  ·  Tkinter 后台线程  ·  3 个随机种子可复现',
      fill=PALE_GRAY, color=MUTED, size=9.5, accent=None)
footer(s, 4)
notes(s, '系统（40 秒）：这是程序的主界面。左边配置参数，右边是训练监控。程序还有成员推断、隐私预算、对比实验三个页签。'
         '训练放在后台线程，界面不会卡住；结果可以导出 JSON。')

# ================================================================ 05 攻击方法
s = new_slide()
header(s, '03 / 攻击', '影子模型让攻击者在不接触训练数据的情况下推断成员', 26)

# target row
rect(s, 0.62, 1.75, 2.05, 1.0)
shape_text(s.shapes[-1], '目标训练集', '4 000 条', 12, 9)
arrow(s, 2.72, 2.25, 3.02, 2.25)
rect(s, 3.02, 1.75, 2.00, 1.0, fill=PALE_BLUE, line_color=BLUE, line_w=1.1)
shape_text(s.shapes[-1], '目标模型', '784-128-10', 12, 9, BLUE)
arrow(s, 5.07, 2.25, 5.37, 2.25)
rect(s, 5.37, 1.75, 2.00, 1.0)
shape_text(s.shapes[-1], '目标输出', 'p(y|x)', 12, 9)

# shadow row
rect(s, 0.62, 3.95, 2.05, 1.0, fill=PALE_TEAL, line_color=TEAL, line_w=1.1)
shape_text(s.shapes[-1], '影子训练集 ×4', '各 4 000 条', 11.5, 8.8, TEAL)
arrow(s, 2.72, 4.45, 3.02, 4.45)
rect(s, 3.02, 3.95, 2.00, 1.0, fill=PALE_TEAL, line_color=TEAL, line_w=1.1)
shape_text(s.shapes[-1], '影子模型 ×4', '同结构 / 同算法', 11.5, 8.8, TEAL)
arrow(s, 5.07, 4.45, 5.37, 4.45)
rect(s, 5.37, 3.95, 2.05, 1.0, fill=PALE_TEAL, line_color=TEAL, line_w=1.1)
shape_text(s.shapes[-1], '4 维特征', '置信度·熵·正确性', 11.5, 8.8, TEAL)
arrow(s, 7.47, 4.45, 7.77, 4.45)
rect(s, 7.77, 3.95, 2.05, 1.0, fill=PALE_RED, line_color=RED, line_w=1.1)
shape_text(s.shapes[-1], '攻击器', '阈值 / 逻辑回归', 11.5, 8.8, RED)
arrow(s, 9.87, 4.45, 10.17, 4.45)
rect(s, 10.17, 3.95, 2.10, 1.0, fill=PALE_RED, line_color=RED, line_w=1.1)
shape_text(s.shapes[-1], 'TPR / FPR', '优势 = TPR−FPR', 11.5, 8.8, RED)

text(s, 0.62, 3.57, 8.0, 0.28, '攻击者只使用影子模型的输出，不接触目标训练数据。', 9.5, MUTED)
text(s, 7.77, 5.16, 4.5, 0.26, '黑盒攻击假设', 8.5, TEAL, True)
strip(s, 0.62, 5.78, 12.09, 0.58,
      '评估：4 000 成员 vs 4 000 非成员   ·   指标：TPR、FPR、攻击优势、AUC',
      fill=PALE_BLUE, color=NAVY, size=11.5, accent=BLUE)
text(s, 0.62, 6.50, 11.8, 0.40,
     '训练好后，把目标模型的输出送入同一攻击器；LR 使用置信度、最大置信度、熵、是否正确 4 维特征。', 9.0, MUTED)
footer(s, 5)
notes(s, '攻击（55 秒）：成员推断用影子模型。我们用和目标模型完全相同的结构、相同的训练算法，在 4 个影子训练集上各训练一个模型。'
         '影子模型自己的训练样本是成员，影子留出集是非成员。用这些输出训练一个攻击器：阈值攻击只看真实类别置信度；'
         '逻辑回归攻击看置信度、熵、是否预测正确。最后在目标模型上评估 TPR、FPR 和攻击优势。')

# ================================================================ 06 DP-SGD
s = new_slide()
header(s, '04 / 防护', 'DP-SGD：把单个样本的影响裁剪到 C，再用噪声淹没', 26)

steps = [
    ('小批量 B', '泊松采样 q=B/n'),
    ('逐样本梯度', 'g_i = ∇ℓ(x_i)'),
    ('裁剪', 'min(1, C/‖g_i‖)'),
    ('加噪', 'N(0, σ²C²)'),
    ('平均更新', 'θ ← θ − η·g̃'),
]
for i, (t, d) in enumerate(steps):
    x = 0.62 + i * 2.44
    shp = rect(s, x, 1.95, 2.30, 1.05, fill=WHITE, line_color=BLUE if i < 3 else TEAL,
               line_w=1.0, shape=MSO_SHAPE.CHEVRON)
    shape_text(shp, t, d, 11.5, 8.3, BLUE if i < 3 else TEAL, MUTED)
text(s, 0.62, 1.55, 10.0, 0.26, '一次参数更新', 9.5, MUTED, True)

rect(s, 0.62, 3.35, 12.09, 0.85, fill=PALE_BLUE, line_color=None, radius=0.04)
text(s, 0.95, 3.48, 11.5, 0.55,
     'g̃ = 1/B ( Σ_i clip(g_i, C) + N(0, σ²C²) )',
     20, NAVY, False, font=MONO)

cols = [
    ('隐私放大', 'q 越小，ε 越小', '泊松采样让“是否选中”也成为随机变量'),
    ('噪声尺度', 'σC 与敏感度 C 匹配', '每个坐标独立加高斯噪声，满足高斯机制'),
    ('RDP 会计', '由目标 ε 反解 σ', 'T 步组合后换算成 (ε, δ) 上界'),
]
for i, (k, v, d) in enumerate(cols):
    x = 0.62 + i * 4.05
    text(s, x, 4.55, 3.7, 0.30, k, 12, TEAL, True)
    text(s, x, 4.91, 3.7, 0.30, v, 12.5, NAVY, True)
    text(s, x, 5.28, 3.75, 0.55, d, 9.5, MUTED, False, line=1.3)
strip(s, 0.62, 6.18, 12.09, 0.52,
      '每一步满足高斯机制；T 步组合后由 RDP 矩估计给出 (ε, δ) 上界。',
      fill=PALE_TEAL, color=TEAL, size=11, bold=True, accent=TEAL)
footer(s, 6)
notes(s, 'DP-SGD（65 秒）：DP-SGD 的关键，是让单个样本对参数更新的影响有上界。每个样本先算梯度，按范数裁剪到不超过 C；'
         '再把所有裁剪后的梯度求和，加入方差为 σ²C² 的高斯噪声，最后除以期望批大小。噪声尺度 σC 和敏感度 C 匹配，'
         '所以满足高斯机制。训练用泊松采样，每个样本以 q=B/n 的概率被选中，带来隐私放大。'
         '多步组合用 RDP 矩估计换算成 (ε, δ)。')

# ================================================================ 07 核心代码
s = new_slide()
header(s, '04 / 实现', '核心实现：16 行完成裁剪与加噪，RDP 把噪声换算成 ε', 25)
pic(s, os.path.join(RES, 'code_dp_small.png'), 0.62, 1.55, 7.95)
rect(s, 0.62, 1.55, 7.95, 3.58, fill=None, line_color=LINE, line_w=0.8)
text(s, 0.62, 5.20, 7.0, 0.24, 'dpguard/model.py · L53–L68', 8.2, MUTED)

code_items = [
    ('①  逐样本范数', 'grad_sq_norms 直接算 ‖g_i‖²，避免构造高维逐样本梯度张量。'),
    ('②  裁剪', 'coef = min(1, C/‖g_i‖)，同一个系数同时缩放 d1 与 d2。'),
    ('③  加噪', 'noise_std = σC，四个参数矩阵逐坐标独立加噪。'),
]
for i, (k, v) in enumerate(code_items):
    y = 1.58 + i * 1.18
    text(s, 8.95, y, 3.6, 0.26, k, 11.5, TEAL, True)
    text(s, 8.95, y + 0.30, 3.62, 0.62, v, 9.4, MUTED, False, line=1.3)

rect(s, 8.95, 5.12, 3.75, 1.28, fill=PALE_BLUE, line_color=None, radius=0.05)
text(s, 9.10, 5.22, 3.4, 0.24, 'RDP 预算换算', 9, BLUE, True)
text(s, 9.10, 5.50, 3.45, 0.30, 'ε = min_α [T·ε_RDP(α) + log(1/δ)/(α−1)]',
     9.2, NAVY, False, font=MONO)
text(s, 9.10, 5.94, 3.35, 0.26, '数值校验误差 7.1×10⁻¹⁵', 8.2, MUTED)
footer(s, 7)
notes(s, '代码（45 秒）：这是 DP-SGD 的核心 16 行。第一步算每个样本梯度的范数，不需要真的构造高维张量；'
         '第二步按 min(1, C/‖g‖) 裁剪；第三步给四个参数矩阵加标准差 σC 的噪声。右下是 RDP 预算换算：'
         '按阶数 α 算单步 RDP，组合后再加 log(1/δ)/(α−1)，取最小值。这个实现和数值积分的误差是 7.1×10⁻¹⁵。')

# ================================================================ 08 实验设置
s = new_slide()
header(s, '05 / 实验', 'MNIST 上 4 000 条训练样本，3 个种子，双攻击器评估', 26)
text(s, 0.62, 1.50, 6.0, 0.26, '数据划分（已使用 38k / 60k）', 9.2, MUTED, True)

segs = [
    ('成员\n4k', 4, BLUE), ('非成员\n4k', 4, RGBColor(0xB7, 0xC4, 0xD1)),
    ('影子训练 4×4k', 16, TEAL), ('影子留出\n4k', 4, RGBColor(0x8F, 0xD3, 0xC8)),
    ('官方测试\n10k', 10, AMBER),
]
total = sum(v for _, v, _ in segs)
x = 0.62
for label, v, color in segs:
    wseg = 12.09 * v / total
    rect(s, x, 1.90, wseg - 0.025, 0.52, fill=color, line_color=None, radius=0.02)
    x += wseg
# legend under bar（等距排布，避免短分段标签重叠）
for i, (label, v, color) in enumerate(segs):
    x = 0.62 + i * 2.42
    rect(s, x, 2.62, 0.12, 0.12, fill=color, line_color=None, radius=0)
    text(s, x + 0.18, 2.57, 2.15, 0.24, label.replace('\n', ' '), 8.3, MUTED)

text(s, 0.62, 3.15, 5.6, 0.30, '模型与训练', 13, NAVY, True)
rich(s, 0.62, 3.52, 5.7, 2.20, [
    ('MLP 784-128-10，ReLU + softmax', 10.8, INK, False, 0, 5),
    ('普通：60 epochs，lr=0.1，batch=128', 10.8, MUTED, False, 0, 5),
    ('DP：40 epochs，lr=0.25，batch=250', 10.8, MUTED, False, 0, 5),
    ('C=2，δ=1e-5，σ 由目标 ε 反解', 10.8, MUTED, False, 0, 0),
], line=1.25)

text(s, 6.90, 3.15, 5.6, 0.30, '评估与指标', 13, NAVY, True)
rich(s, 6.90, 3.52, 5.7, 2.20, [
    ('4 个影子模型，各 4 000 条训练样本', 10.8, INK, False, 0, 5),
    ('阈值攻击 + 逻辑回归攻击', 10.8, MUTED, False, 0, 5),
    ('指标：TPR、FPR、攻击优势、AUC', 10.8, MUTED, False, 0, 5),
    ('所有结果为 3 个随机种子的均值', 10.8, MUTED, False, 0, 0),
], line=1.25)
text(s, 0.62, 5.18, 12.0, 0.30,
     '7 组模型 × 3 个随机种子 = 21 次完整评估；每次评估训练 5 个模型（目标 + 4 影子）。',
     10.2, MUTED)
strip(s, 0.62, 6.20, 12.09, 0.50,
      '官方 10 000 条测试集只用于分类精度，不参与成员 / 非成员划分。',
      fill=PALE_GRAY, color=MUTED, size=10.2)
footer(s, 8)
notes(s, '实验设置（30 秒）：MNIST 上取 4 000 条做目标训练集，另取 4 000 条做目标留出集；4 个影子模型各 4 000 条；'
         '官方 10k 测试集只评估精度，不参与攻击划分。普通模型 60 轮，DP 模型 40 轮，裁剪阈值 C=2。'
         '所有指标跑 3 个随机种子取均值。')

# ================================================================ 09 结果主图
s = new_slide()
header(s, '05 / 结果', 'ε=8：精度只降 3.0 个百分点，攻击优势下降 70%', 26)
pic(s, os.path.join(ASSETS, 'slide_tradeoff.png'), 0.55, 1.55, 9.0)
rect(s, 9.82, 1.70, 2.88, 1.22, fill=PALE_BLUE, line_color=None, radius=0.05)
text(s, 10.00, 1.82, 2.5, 0.34, '92.5 → 89.5', 21, BLUE, True, font=MONO)
text(s, 10.00, 2.22, 2.5, 0.26, '测试精度 (%)', 9, MUTED)
text(s, 10.00, 2.48, 2.5, 0.26, '−3.0 pp', 9.5, BLUE, True)
rect(s, 9.82, 3.04, 2.88, 1.22, fill=PALE_RED, line_color=None, radius=0.05)
text(s, 10.00, 3.16, 2.5, 0.34, '8.9 → 2.7', 21, RED, True, font=MONO)
text(s, 10.00, 3.56, 2.5, 0.26, '攻击优势 (pp)', 9, MUTED)
text(s, 10.00, 3.82, 2.5, 0.26, '−70%', 9.5, RED, True)
text(s, 9.82, 4.48, 2.9, 0.30, 'AUC (LR)', 9, MUTED, True)
text(s, 9.82, 4.78, 2.9, 0.40, '0.574 → 0.512', 13, NAVY, True, font=MONO)
text(s, 9.82, 5.12, 2.9, 0.44, '接近随机猜测 0.5', 8.8, MUTED)
strip(s, 0.62, 5.60, 12.09, 0.56,
      'ε=2：84.0% / 1.8%     ε=0.5：54.4% / 0.7%     数据为 3 个种子均值',
      fill=PALE_TEAL, color=TEAL, size=10.8, bold=True, accent=TEAL)
text(s, 0.62, 6.40, 9.8, 0.24,
     'DP-SGD 在 ε≤8 的五个预算下，攻击优势均不超过 2.8%，较非私有模型下降 69%–92%。',
     9.4, MUTED)
footer(s, 9)
notes(s, '主结果（60 秒）：这张图左边是测试精度，右边是攻击优势。非私有模型精度 92.5%，攻击优势 8.9 个百分点；'
         'ε=8 的 DP 模型精度 89.5%，只降了 3 个百分点，但攻击优势降到 2.7 个百分点，下降约 70%。'
         'ε=2 时精度 84.0%、优势 1.8%；ε=0.5 时精度 54.4%、优势 0.7%。这就是隐私-效用权衡。')

# ================================================================ 10 攻击视角
s = new_slide()
header(s, '05 / 结果', 'DP 把攻击 AUC 拉回 0.5 附近，早停只能部分缓解', 25)
pic(s, os.path.join(ASSETS, 'slide_roc.png'), 0.55, 1.55, 6.35)

metrics = [
    ('非私有', 'AUC 0.574  ·  优势 8.9%', RED),
    ('早停', 'AUC 0.537  ·  优势 4.1%', AMBER),
    ('DP ε=2', 'AUC 0.505  ·  优势 1.8%', BLUE),
]
for i, (k, v, color) in enumerate(metrics):
    y = 1.72 + i * 1.22
    rect(s, 7.28, y + 0.08, 0.12, 0.12, fill=color, line_color=None, radius=0)
    text(s, 7.52, y, 5.0, 0.32, k, 15, color, True)
    text(s, 7.52, y + 0.36, 5.1, 0.30, v, 10.5, MUTED)
    if i < 2:
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(7.28), Inches(y + 0.94),
                                   Inches(12.35), Inches(y + 0.94))
        c.line.color.rgb = LINE
        c.line.width = Pt(0.7)
text(s, 7.28, 5.18, 5.0, 0.46, 'LR 攻击 > 阈值攻击\n0.574 vs 0.524', 9.6, TEAL, True, line=1.3)
strip(s, 0.62, 6.32, 12.09, 0.52,
      '噪声削弱了置信度、熵与正确性之间的相关性；DP 后两种攻击都接近随机猜测。',
      fill=PALE_TEAL, color=TEAL, size=10.5, bold=True, accent=TEAL)
footer(s, 10)
notes(s, '攻击视角（50 秒）：这张 ROC 更能说明问题。非私有模型的 LR 攻击 AUC 是 0.574，明显高于随机猜测；'
         '早停把它降到 0.537，但早停没有最坏情况下的隐私上界；DP ε=2 的两种攻击 AUC 都只有 0.505 左右，'
         '基本回到随机猜测。逻辑回归攻击比单阈值攻击更强，因为它同时用了置信度、熵和正确性。')

# ================================================================ 11 总结
s = new_slide(NAVY)
pic(s, os.path.join(ASSETS, 'cover_bg.png'), 0, 0, W, H)
text(s, 0.78, 0.70, 3.0, 0.28, '06 / 总结', 10.5, RGBColor(0x7F, 0xE0, 0xD4), True)
text(s, 0.78, 1.22, 8.8, 0.85, '让隐私风险可见，让防护强度可调', 34, WHITE, True)
text(s, 0.78, 2.25, 7.6, 0.34, '三件事，构成一个完整的隐私机器学习闭环。', 12.5, RGBColor(0xB9, 0xC9, 0xD8))

lines = [
    ('攻击', '4 影子模型 + 双攻击器，量化训练集泄露'),
    ('防护', 'DP-SGD + RDP，ε 可调、可证明'),
    ('系统', 'Tkinter 桌面闭环，3 个种子复现'),
]
for i, (k, v) in enumerate(lines):
    y = 3.05 + i * 0.70
    text(s, 0.78, y, 0.9, 0.30, k, 12, RGBColor(0x7F, 0xE0, 0xD4), True)
    text(s, 1.72, y - 0.02, 7.6, 0.34, v, 13, WHITE, False)

text(s, 0.78, 5.28, 4.4, 0.70, '3.0 pp', 28, WHITE, True, font=MONO)
text(s, 0.78, 5.95, 4.4, 0.28, 'ε=8 的精度代价', 9.5, RGBColor(0x8F, 0xA6, 0xB8))
text(s, 4.55, 5.28, 4.4, 0.70, '70%', 28, RGBColor(0x7F, 0xE0, 0xD4), True, font=MONO)
text(s, 4.55, 5.95, 4.4, 0.28, '成员推断风险下降', 9.5, RGBColor(0x8F, 0xA6, 0xB8))
text(s, 8.35, 5.28, 4.2, 0.70, 'ε = 8', 28, WHITE, True, font=MONO)
text(s, 8.35, 5.95, 4.2, 0.28, '可调的隐私预算', 9.5, RGBColor(0x8F, 0xA6, 0xB8))
text(s, 0.78, 6.72, 7.6, 0.26, '下一步：CIFAR-10 / CNN、白盒攻击、自适应裁剪', 9.2, RGBColor(0x8F, 0xA6, 0xB8))
text(s, 10.7, 6.68, 1.9, 0.30, '谢谢，欢迎提问', 10.5, RGBColor(0x7F, 0xE0, 0xD4), True, align=PP_ALIGN.RIGHT)
notes(s, '总结（35 秒）：这个项目做了三件事：用影子模型和双攻击器把训练集泄露量化；用 DP-SGD 和 RDP 做可证明、可调的防护；'
         '把训练、攻击、预算、对比做成一个桌面程序。在 ε=8 时，用 3 个百分点的精度代价，换来了约 70% 的成员推断风险下降。'
         '下一步可以把数据扩展到 CIFAR-10/CNN，加入白盒攻击和自适应裁剪。')

# ================================================================ 备份 1
s = new_slide()
header(s, '备份 / 完整结果', '七个模型的完整结果（3 个随机种子均值）', 24)
rows = [['模型', '测试精度', '训练精度', '攻击准确率', '攻击优势', 'AUC(LR)', 'ε']]
labels = ['非私有', '非私有 + 早停', 'DP-SGD', 'DP-SGD', 'DP-SGD', 'DP-SGD', 'DP-SGD']
A = __import__('json').load(open(os.path.join(RES, 'aggregate.json'), encoding='utf-8'))
for i, a in enumerate(A):
    rows.append([labels[i], '%.1f%%' % (100 * a['test_acc']), '%.1f%%' % (100 * a['train_acc']),
                 '%.1f%%' % (100 * a['threshold_acc']), '%.1f%%' % (100 * a['threshold_advantage']),
                 '%.3f' % a['logistic_auc'], '—' if a['eps'] is None else '%.1f' % a['eps']])
tbl_shape = s.shapes.add_table(len(rows), len(rows[0]), Inches(0.62), Inches(1.55),
                               Inches(12.09), Inches(3.8))
tbl = tbl_shape.table
widths = [2.0, 1.7, 1.7, 1.7, 1.7, 1.5, 1.1]
for i, wd in enumerate(widths):
    tbl.columns[i].width = Inches(wd)
for r, row in enumerate(rows):
    tbl.rows[r].height = Inches(0.48)
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.margin_left = Inches(0.05)
        cell.margin_right = Inches(0.05)
        cell.margin_top = Inches(0.02)
        cell.margin_bottom = Inches(0.02)
        cell.text = ''
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = val
        run.font.name = FONT
        run.font.size = Pt(10.5 if r else 10.5)
        run.font.bold = (r == 0)
        run.font.color.rgb = WHITE if r == 0 else INK
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if r == 0 else (WHITE if r % 2 else PALE_GRAY)
strip(s, 0.62, 5.72, 12.09, 0.50,
      '非私有 → DP ε=8：测试精度 92.5% → 89.5%，攻击优势 8.9% → 2.7%。',
      fill=PALE_TEAL, color=TEAL, size=10.8, bold=True, accent=TEAL)
text(s, 0.62, 6.40, 11.5, 0.26, '测试精度为官方 10k 测试集；攻击指标在 4 000 成员 / 4 000 非成员上评估。', 8.8, MUTED)
footer(s, 12, '备份材料')
notes(s, '备用。如果老师问完整结果，可以切到这页。七个模型的三种子均值都在表里。')

# ================================================================ 备份 2
s = new_slide()
header(s, '备份 / 隐私会计', 'RDP 会计与 DP 超参数选择', 24)
rich(s, 0.62, 1.60, 6.3, 4.6, [
    ('数值校验', 13, TEAL, True, 0, 6),
    ('单步 RDP 与对数域数值积分的最大绝对误差为 7.1×10⁻¹⁵。', 10.8, INK, False, 0, 10),
    ('q=1 时退化为高斯机制的解析解 α/(2σ²)。', 10.8, INK, False, 0, 10),
    ('矩估计在 α∈[2, 4096] 上取最小 ε。', 10.8, MUTED, False, 0, 16),
    ('超参数搜索', 13, TEAL, True, 0, 6),
    ('在独立验证集上搜索 C∈{2,4,8}、lr∈{0.25,0.5,1.0}。', 10.8, INK, False, 0, 6),
    ('五个隐私预算下均选择 C=2、lr=0.25。', 10.8, INK, False, 0, 6),
    ('验证集不参与成员/非成员评估。', 10.8, MUTED, False, 0, 0),
], line=1.25)
# sigma table
sig = [['目标 ε', '噪声乘子 σ', '核算 ε', '训练步数'],
       ['8.0', '1.340', '7.9996', '640'],
       ['4.0', '2.237', '3.9999', '640'],
       ['2.0', '4.096', '2.0000', '640'],
       ['1.0', '7.866', '1.0000', '640'],
       ['0.5', '15.441', '0.5000', '640']]
tbl = s.shapes.add_table(len(sig), 4, Inches(7.35), Inches(1.75), Inches(5.3), Inches(2.5)).table
for i, wd in enumerate([1.1, 1.5, 1.15, 1.25]):
    tbl.columns[i].width = Inches(wd)
for r, row in enumerate(sig):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = ''
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = val
        run.font.name = FONT
        run.font.size = Pt(10)
        run.font.bold = (r == 0)
        run.font.color.rgb = WHITE if r == 0 else INK
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if r == 0 else (WHITE if r % 2 else PALE_GRAY)
text(s, 7.35, 4.45, 5.3, 0.28, 'q=0.0625，δ=1e-5，T=640', 9, MUTED)
strip(s, 0.62, 6.18, 12.09, 0.48,
      '隐私预算不是“调出来的”，是由 q、σ、T 和 δ 共同决定的。',
      fill=PALE_BLUE, color=NAVY, size=10.5, accent=BLUE)
footer(s, 13, '备份材料')
notes(s, '备用。老师如果问 RDP 是否正确、σ 怎么选，可以看这页。')

# ================================================================ 备份 3
s = new_slide()
header(s, '备份 / 界面', '成员推断、对比实验与隐私预算页面', 24)
pics = [('gui_attack.png', '成员推断：ROC 与置信度分布'),
        ('gui_compare.png', '对比实验：普通 vs DP'),
        ('gui_budget.png', '隐私预算：ε-σ 曲线')]
for i, (fn, cap) in enumerate(pics):
    x = 0.62 + i * 4.10
    pic(s, os.path.join(RES, 'screenshots', fn), x, 1.55, 3.85)
    text(s, x, 4.60, 3.85, 0.26, cap, 9.2, MUTED, True)
text(s, 0.62, 5.20, 11.9, 0.60,
     '三个页面共享同一套结果对象：训练 → 攻击 → 预算 → 对比，无需重复实验。',
     11, NAVY, False)
footer(s, 14, '备份材料')
notes(s, '备用。展示程序的其他页面。')

prs.save(OUT)
print('saved', OUT)
