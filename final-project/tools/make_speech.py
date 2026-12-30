# -*- coding: utf-8 -*-
"""生成 8 分钟汇报稿 docx"""
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'ppt', '汇报稿-8分钟.docx')
os.makedirs(os.path.dirname(OUT), exist_ok=True)

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.5)
sec.right_margin = Cm(2.5)
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(2.2)

style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(11)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')


def run(p, text, size=11, bold=False, font='宋体', color=None):
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.name = 'Times New Roman'
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), font)
    if color:
        from docx.shared import RGBColor
        r.font.color.rgb = RGBColor(*color)
    return r


def para(text='', size=11, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         indent=True, before=0, after=4, line=1.35, font='宋体'):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if indent:
        pf.first_line_indent = Pt(size * 2)
    run(p, text, size, bold, font)
    return p


def heading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run(p, text, 14, True, '黑体')


def bullets(items, size=11):
    for it in items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.7)
        p.paragraph_format.first_line_indent = Cm(-0.35)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.3
        run(p, '• ' + it, size)


def set_cell(cell, text, bold=False, size=9.5):
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size = Pt(size)
    r.font.bold = bold


def borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '4')
        el.set(qn('w:color'), 'A6A6A6')
        b.append(el)
    tblPr.append(b)


# ---------------- title
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(8)
run(p, '基于差分隐私 SGD 的隐私保护机器学习系统', 18, True, '黑体')
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(p, '8 分钟汇报稿', 15, True, '黑体')
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(p, '陈思妍 · 2023141420127 · 网络空间安全学院 · 指导教师 杨进', 9.5, False, '宋体')
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(p, '配套 PPT：DPGuard-8分钟汇报.pptx（主报告 11 页，备用 3 页）', 9, False, '宋体')

# ---------------- usage
heading('使用说明')
para('总时长按 8:00 设计，每页给出建议起止时间。方括号中的内容是动作提示，不念出来。'
     '语速控制在每分钟 190–210 字，翻页后停半秒再开口。若现场超时，优先压缩第 3 页和第 8 页，'
     '第 9 页的三组数字不要省。', 10.5)
para('答辩时先讲“问题—方法—证据—结论”，不要按论文目录逐条念；公式只解释含义，不逐符号念。', 10.5)

# ---------------- timing table
heading('时间分配')
rows = [
    ('0:00–0:20', '1', '封面与开场', '自我介绍、一句话点题'),
    ('0:20–1:05', '2', '问题：成员推断', '置信度差异、TPR−FPR'),
    ('1:05–1:40', '3', '缺口与贡献', '训练侧 / 评估侧 → 闭环'),
    ('1:40–2:25', '4', '系统总览', '桌面程序、四个页签'),
    ('2:25–3:20', '5', '攻击方法', '影子模型 + 双攻击器'),
    ('3:20–4:25', '6', 'DP-SGD', '裁剪、加噪、RDP'),
    ('4:25–5:10', '7', '核心代码', '16 行 + 预算换算'),
    ('5:10–5:40', '8', '实验设置', '数据划分、3 个种子'),
    ('5:40–6:35', '9', '主结果', '精度 / 优势 / ε 权衡'),
    ('6:35–7:15', '10', '攻击视角', 'ROC、AUC、早停对比'),
    ('7:15–8:00', '11', '总结', '三件事 + 下一步'),
]
t = doc.add_table(rows=1 + len(rows), cols=4)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
t.autofit = False
borders(t)
widths = [2.5, 1.2, 4.2, 8.2]
for i, wd in enumerate(widths):
    t.columns[i].width = Cm(wd)
for r, row in enumerate([('时间', 'PPT 页', '内容', '讲述重点')] + rows):
    for c, val in enumerate(row):
        t.cell(r, c).width = Cm(widths[c])
        set_cell(t.cell(r, c), val, bold=(r == 0), size=9.5)

# ---------------- script
heading('一、开场（0:00–0:20，第 1 页）')
para('各位老师好，我是网络空间安全学院的陈思妍。我的期末项目是《基于差分隐私 SGD 的隐私保护机器学习系统》。'
     '一句话概括：模型会记住训练数据，我做的是让这种泄露看得见、量得准，并且能用差分隐私把它压下去。')

heading('二、问题：模型会记住训练数据（0:20–1:05，第 2 页）')
para('先看问题。同一个模型、同一条记录，如果它在训练集里，模型往往给它更高的置信度。'
     '左边是输入、模型和输出；右边是两类查询：训练成员 0.98，非成员 0.71。这个差异就是成员推断攻击的入口。'
     '攻击者不需要模型参数，只看输出，就能判断某条记录是否参与过训练。'
     '我们用攻击优势 TPR 减 FPR 来量化：这个值越高，模型对训练集的泄露越严重。')

heading('三、缺口与贡献（1:05–1:40，第 3 页）')
para('现有工作其实两边都很成熟：训练侧有 DP-SGD、Opacus、TensorFlow Privacy；评估侧有影子模型和成员推断。'
     '但它们常常是分开的。我的工作是把它们串成一个闭环：可复现的攻击、可证明的防护、可交互的系统。')

heading('四、系统总览（1:40–2:25，第 4 页）')
para('这是 DPGuard 的主界面。左边配置训练样本、隐藏层、学习率和隐私参数；右边实时显示准确率和损失。'
     '另外三个页签分别是成员推断、隐私预算和对比实验。训练放在后台线程，界面不卡；结果可以导出 JSON。'
     '整个程序是 NumPy 手写模型加 Tkinter 界面，不依赖深度学习框架。')

heading('五、攻击方法（2:25–3:20，第 5 页）')
para('攻击怎么做？用 4 个影子模型。它们和目标模型同结构、同算法，但训练数据不同。'
     '影子模型自己的训练样本是成员，影子留出集是非成员。用这些输出训练攻击器：'
     '阈值攻击只看真实类别置信度；逻辑回归攻击用置信度、熵、是否预测正确 4 维特征。'
     '最后在目标模型上评估 TPR、FPR、攻击优势和 AUC。整个攻击器只使用影子模型的输出，不接触目标训练数据。')

heading('六、DP-SGD 与 RDP（3:20–4:25，第 6 页）')
para('防护用 DP-SGD。每个样本先算梯度，按范数裁剪到不超过 C；然后把裁剪后的梯度求和，'
     '加入方差为 σ²C² 的高斯噪声，再除以期望批大小。噪声尺度和敏感度 C 匹配，所以满足高斯机制。'
     '训练用泊松采样，每个样本以 q 等于 B 除以 n 的概率被选中，带来隐私放大。'
     '多步组合用 RDP 矩估计换算成 (ε, δ)。所以 ε 不是拍脑袋，是由 q、σ、步数和 δ 共同决定的。')

heading('七、核心代码（4:25–5:10，第 7 页）')
para('这是核心代码，16 行。第一步算每个样本梯度的范数，直接算平方和，不需要构造高维张量；'
     '第二步按 min(1, C/‖g‖) 裁剪；第三步给四个参数矩阵加标准差 σC 的噪声。'
     '右下是 RDP 预算换算：按阶数 α 算单步 RDP，组合后再加 log(1/δ)/(α−1)，取最小值。'
     '这个实现和数值积分的误差是 7.1×10⁻¹⁵。')

heading('八、实验设置（5:10–5:40，第 8 页）')
para('实验设置：MNIST，4000 条目标训练集，4000 条目标留出集，4 个影子模型各 4000 条；'
     '官方 10k 测试集只评估精度，不参与成员划分。普通模型 60 轮，DP 模型 40 轮，裁剪阈值 C=2，δ=1e-5。'
     '所有指标跑 3 个随机种子取均值。')

heading('九、主结果（5:40–6:35，第 9 页）')
para('这是主结果。左图是测试精度，右图是攻击优势。非私有模型精度 92.5%，攻击优势 8.9 个百分点；'
     'ε=8 的 DP 模型精度 89.5%，只降了 3 个百分点，但攻击优势降到 2.7 个百分点，下降约 70%。'
     '继续压到 ε=2，精度 84.0%、优势 1.8%；ε=0.5，精度 54.4%、优势 0.7%。'
     '在 ε≤8 的五个预算下，优势都不超过 2.8%，较非私有模型下降 69% 到 92%。')

heading('十、攻击视角（6:35–7:15，第 10 页）')
para('再看攻击视角。非私有模型的逻辑回归攻击 AUC 是 0.574；早停降到 0.537，但早停没有最坏情况下的隐私上界；'
     'DP ε=2 的两种攻击都只有 0.505 左右，基本回到随机猜测。LR 比单阈值更强，因为它用了置信度、熵和正确性；'
     'DP 之后，这些特征之间的相关性也被噪声破坏了。')

heading('十一、总结（7:15–8:00，第 11 页）')
para('总结一下：这个项目做了三件事——用影子模型和双攻击器把训练集泄露量化；'
     '用 DP-SGD 和 RDP 做可证明、可调的防护；把训练、攻击、预算、对比做成一个桌面程序。'
     '在 ε=8 时，用 3 个百分点的精度代价，换来约 70% 的成员推断风险下降。'
     '下一步可以把数据扩展到 CIFAR-10 和 CNN，加入白盒攻击和自适应裁剪。我的汇报到这里，谢谢各位老师。')

# ---------------- Q&A
heading('附：常见提问与回答口径')
qa = [
    ('为什么只取 4000 条训练样本？',
     '全量 MNIST 上普通模型泛化太好，成员信号反而弱；4000 条能稳定暴露过拟合，也适合 CPU 快速复现。'
     '我们在 2000/4000/6000 上做过探索，4000 在信号强度和可复现性之间比较平衡；方法本身与数据规模无关。'),
    ('ε=8 是不是太宽松？',
     'ε 是相对保证，8 属于较宽松的场景；报告给出了 8/4/2/1/0.5 的完整曲线。'
     '如果场景更敏感，可以选 ε=2 或 ε=1，代价是精度下降。我们不宣称 8 适合所有业务。'),
    ('DP 的精度代价值得吗？',
     'ε=8 只降 3.0 个百分点，攻击优势下降 70%；ε=2 降 8.5 个百分点，优势下降 79%。'
     '这是可选的权衡，不是固定代价；可以先画曲线，再由业务定 ε。'),
    ('攻击是不是还不够强？',
     '我们用了阈值和逻辑回归两种黑盒攻击，LR 的 AUC 0.574，已经高于单阈值 0.524。'
     '白盒攻击、标签-only 攻击会作为后续工作；因此当前测到的 2.7% 不是“绝对安全线”，而是这个攻击设置下的风险。'),
    ('RDP 会计算得对吗？',
     '单步 RDP 与对数域数值积分的最大误差是 7.1×10⁻¹⁵；q=1 时退化为高斯机制的 α/(2σ²)。'
     '多步按 RDP 线性组合，再按 min 换算成 (ε, δ)，δ=1e-5。'),
    ('和 Opacus / TensorFlow Privacy 有什么区别？',
     '不是性能对标。Opacus 是工程训练库；本项目是教学型实现：全 NumPy 可逐行检查，'
     '并把攻击、防护、预算和 GUI 放在同一个流程里，适合课程演示和隐私风险评估原型。'),
    ('程序真的能跑吗？',
     '能。run_gui.bat 启动；训练、攻击、对比、预算四个页面都跑通过，截图是真实运行画面；'
     '结果可导出 JSON，实验用 3 个种子复现。'),
    ('为什么不用 CNN？',
     '课程方法覆盖神经网络、梯度下降、逻辑回归；MNIST + MLP 在 CPU 上能快速复现完整闭环。'
     'DP-SGD 与模型结构解耦，换成 CNN 只需提供逐样本梯度和范数，这是下一步工作。'),
]
for q, a in qa:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1)
    run(p, 'Q：' + q, 10.5, True, '黑体')
    para('A：' + a, 10.5, indent=False, after=4)

# ---------------- cheat sheet
heading('附：上台速查卡')
bullets([
    '开场：模型会记住训练数据；我让泄露可见、可度量、可证明地降低。',
    '三个数字：92.5→89.5（ε=8 精度）；8.9→2.7（攻击优势）；−70%。',
    '方法关键词：4 影子模型、阈值 + LR、DP-SGD 裁剪 + 噪声、RDP 矩估计。',
    '结论：3.0 个百分点精度代价，换约 70% 成员推断风险下降；ε 可调。',
    '收尾：CIFAR-10 / CNN、白盒攻击、自适应裁剪。',
], 10.5)

doc.save(OUT)
print('saved', OUT)
