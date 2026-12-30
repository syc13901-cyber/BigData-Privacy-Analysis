# -*- coding: utf-8 -*-
"""生成课程期末项目文档（A4，白底黑字，无页眉，页脚页码）"""
import json
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
OUT_DIR = os.path.join(ROOT, 'report')
os.makedirs(OUT_DIR, exist_ok=True)
OUT = os.path.join(OUT_DIR, '基于差分隐私SGD的隐私保护机器学习系统-陈思妍.docx')

with open(os.path.join(RES, 'aggregate.json'), encoding='utf-8') as f:
    A = json.load(f)

SONG = '宋体'
HEI = '黑体'
LATIN = 'Times New Roman'


def pct(x, nd=1):
    return ('%.' + str(nd) + 'f%%') % (100 * x)


def num(x, nd=3):
    return ('%.' + str(nd) + 'f') % x


def set_run(run, font=SONG, size=10, bold=False, underline=False):
    run.font.name = LATIN
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.underline = underline
    run.font.color.rgb = None
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    rfonts.set(qn('w:ascii'), LATIN)
    rfonts.set(qn('w:hAnsi'), LATIN)
    rfonts.set(qn('w:eastAsia'), font)


def para(text='', size=9.5, font=SONG, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         indent=True, before=0, after=1.2, line=1.14, keep=False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if indent:
        pf.first_line_indent = Pt(size * 2)
    pf.keep_with_next = keep
    r = p.add_run(text)
    set_run(r, font, size, bold)
    return p


def heading1(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(8)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.1
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run(r, HEI, 13.5, bold=False)
    return p


def heading2(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(5)
    pf.space_after = Pt(1)
    pf.line_spacing = 1.1
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run(r, HEI, 11.5, bold=False)
    return p


def figure(path, width, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(6)
    r = c.add_run(caption)
    set_run(r, SONG, 8.5)


def set_cell_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '4')
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), '808080')
        borders.append(el)
    tblPr.append(borders)


def table(rows, widths, caption):
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_before = Pt(6)
    c.paragraph_format.space_after = Pt(3)
    c.paragraph_format.keep_with_next = True
    r = c.add_run(caption)
    set_run(r, SONG, 8.5, bold=True)

    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_cell_borders(t)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Cm(widths[j])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            rr = p.add_run(str(val))
            set_run(rr, SONG, 8.5, bold=(i == 0))
    return t


def add_page_number(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld1 = OxmlElement('w:fldChar')
    fld1.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = ' PAGE '
    fld2 = OxmlElement('w:fldChar')
    fld2.set(qn('w:fldCharType'), 'end')
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)
    set_run(run, SONG, 9)


doc = Document()

# 页面设置：A4，与模板一致的页边距
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.8)
sec.right_margin = Cm(2.8)
sec.top_margin = Cm(2.3)
sec.bottom_margin = Cm(2.3)
sec.header_distance = Cm(1.5)
sec.footer_distance = Cm(1.5)

# 默认样式
normal = doc.styles['Normal']
normal.font.name = LATIN
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn('w:eastAsia'), SONG)

# 首页不显示页码，正文页码从 1 开始
sec.different_first_page_header_footer = True
add_page_number(sec)
pg = OxmlElement('w:pgNumType')
pg.set(qn('w:start'), '0')
sec._sectPr.append(pg)

# ---------------------------------------------------------------- 封面
for _ in range(4):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2)
set_run(p.add_run('四  川  大  学'), SONG, 32)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(18)
set_run(p.add_run('网络空间安全学院'), SONG, 28)

for _ in range(2):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(4)
set_run(p.add_run('基于差分隐私 SGD 的'), HEI, 20)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(6)
set_run(p.add_run('隐私保护机器学习系统'), HEI, 20)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
set_run(p.add_run('——成员推断攻击与可证明防护'), SONG, 14)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run(p.add_run('组号：个人项目'), SONG, 14)

for _ in range(3):
    doc.add_paragraph()

fields = [('姓    名', '陈思妍'), ('学    号', '2023141420127'),
          ('学    院', '网络空间安全学院'), ('课程名称', '大数据分析及隐私保护'),
          ('任课教师', '杨    进')]
for label, value in fields:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.6)
    p.paragraph_format.line_spacing = Pt(31)
    p.paragraph_format.space_after = Pt(0)
    set_run(p.add_run('%s：%s' % (label, value)), SONG, 16)

for _ in range(1):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run(p.add_run('2026 年 12 月'), SONG, 16)

doc.add_page_break()

# ---------------------------------------------------------------- 正文
heading1('一、项目名称与意义')
para('项目名称：DPGuard——基于差分隐私随机梯度下降（DP-SGD）的隐私保护机器学习系统。')
para('机器学习模型正在成为数据价值释放的主要方式，但模型在训练过程中会“记住”训练样本的统计特征，'
     '攻击者仅凭模型输出就可能判断某条个人记录是否参与过训练。成员推断攻击（Membership Inference Attack）'
     '把这种风险变成了可测量的指标：攻击优势越高，模型对训练集的泄露越严重。差分隐私（Differential Privacy）'
     '从数学上限制单个样本对输出分布的影响，是能给出最坏情况隐私上界的主流框架；DP-SGD 则是把差分隐私'
     '落到深度神经网络训练过程的标准算法。')
para('本项目的意义在于把“攻击—防护—度量”做成一个完整闭环：先实现成员推断攻击，让隐私泄露可见、可量化；'
     '再用 DP-SGD 对训练过程施加可证明的隐私保护；最后用 Rényi 差分隐私（RDP）矩估计把噪声强度换算为'
     '隐私预算 ε，在桌面程序中直观展示精度与隐私的权衡。项目覆盖神经网络、梯度下降、逻辑回归、'
     '隐私会计等课程方法，也提供了一个可复现、可交互的隐私机器学习实验平台。')

heading1('二、项目背景与相关工作')
para('大数据分析与模型服务使“数据可用不可见”成为刚需。《中华人民共和国个人信息保护法》等法规对个人信息处理'
     '提出了明确要求，模型训练环节的隐私风险因此受到持续关注。与传统的数据库访问控制不同，机器学习模型的'
     '泄露发生在输出层：同一模型对训练样本和未见样本的置信度、损失或预测正确率往往存在系统性差异，这种差异'
     '正是成员推断攻击的入口。')
para('Shokri 等人在 2017 年提出基于影子模型（shadow model）的成员推断框架，用多个与目标模型同分布、同算法的'
     '影子模型模拟攻击者能力，在缺少目标训练数据的情况下训练攻击分类器；Yeom 等人从过拟合角度给出了成员推断'
     '风险与泛化误差之间的联系；Carlini 等人进一步指出，在数据分布尾部，成员推断可以非常精确。这些工作说明，'
     '仅靠“不公开模型参数”并不足以保护训练数据。')
para('差分隐私由 Dwork 等人系统化，其 (ε, δ) 定义要求相邻数据集的输出分布足够接近。Abadi 等人在 2016 年提出 '
     'DP-SGD：对每个样本的梯度做范数裁剪，再对梯度和加入高斯噪声，配合泊松采样与隐私放大，使深度网络训练'
     '满足可证明的隐私上界；Mironov 提出的 RDP 为多步组合提供了紧致的会计方法。工业界已有 Opacus、'
     'TensorFlow Privacy 等实现，国内高校与企业在联邦学习、隐私计算平台方面也持续投入。不过，现有工具大多'
     '侧重“训练”或“攻击”一端，把攻击评估、隐私会计与可视化界面放进同一系统的教学型实现仍然较少，'
     '这正是本项目要补齐的部分。')

heading1('三、系统主要功能')
para('系统采用“配置—训练—攻击—度量—对比”的工作流，主要功能如下：')
para('（1）实验配置：选择训练样本规模、隐藏层单元数、学习率与训练轮数，并在普通 SGD、早停、DP-SGD 三种模式'
     '之间切换；DP 模式下可设置目标隐私预算 ε 与裁剪阈值 C。（2）训练监控：实时绘制训练/验证准确率与交叉熵'
     '损失曲线，训练在后台线程执行，界面保持响应。（3）成员推断：自动训练 4 个影子模型，分别用阈值攻击和'
     '逻辑回归攻击评估目标模型，给出 TPR、FPR、攻击准确率、攻击优势、AUC 与 ROC 曲线。'
     '（4）隐私预算：基于 RDP 矩估计计算 ε，展示 ε-σ 曲线以及各目标 ε 对应的噪声乘子与训练步数。'
     '（5）对比实验：一键训练普通模型与 DP 模型，输出精度-隐私对比柱状图和结果表。（6）结果导出：'
     '把当前会话的训练历史、攻击指标与对比结果保存为 JSON，便于复现。系统主界面如图1所示。')
figure(os.path.join(RES, 'screenshots', 'gui_train.png'), 14.2,
       '图1  DPGuard 桌面程序主界面（训练监控）')

heading1('四、系统设计与核心代码')
heading2('4.1 总体架构')
para('系统分为数据层、模型与训练层、隐私会计、攻击评估和应用层五个部分。数据层把 MNIST 的 60 000 张'
     '训练图像划分为互不重叠的目标训练集、目标留出集、4 个影子训练集和影子留出集，成员与非成员各 4 000 条，'
     '保证攻击评估的两类样本均衡；模型与训练层用 NumPy 手写 784-128-10 的多层感知机及反向传播，普通 SGD 与 '
     'DP-SGD 共用同一套前向/反向代码；隐私会计把噪声乘子换算为 (ε, δ)；攻击评估用影子模型拟合攻击器并在'
     '目标模型上评估；应用层用 Tkinter 组织交互与可视化。')

heading2('4.2 多层感知机与普通 SGD')
para('网络输入为 784 维归一化像素，隐藏层 128 个 ReLU 单元，输出层 10 类 softmax。前向计算为 '
     'z = W₁x + b₁，a = ReLU(z)，p = softmax(W₂a + b₂)；损失采用交叉熵 L = −log p_y。反向传播时，'
     '输出层误差为 p − y，经 W₂ 转置回传并乘 ReLU 的导数得到隐藏层误差。普通 SGD 每轮打乱数据、按批求平均'
     '梯度更新参数；早停模式留出 10% 样本作为验证集，验证精度连续 3 轮不提升即停止并恢复最优参数。'
     '图2给出前向与反向传播的核心实现。')
figure(os.path.join(RES, 'code_mlp.png'), 13.0,
       '图2  多层感知机的前向与反向传播')

heading2('4.3 DP-SGD：逐样本裁剪与高斯噪声')
para('DP-SGD 的关键是把“单个样本能造成多大影响”限制在一个常数内。图3给出裁剪与加噪的实现：先正常'
     '前向、反向得到逐样本误差项，再计算每个样本梯度的范数；当裁剪阈值 C 给定时，按 '
     'g_i ← g_i · min(1, C/‖g_i‖) 缩放该样本在输出层和隐藏层的误差项。由于同一误差项同时决定 W 与 b 的'
     '梯度，缩放误差项等价于缩放整个逐样本梯度，因此无需显式构造高维的逐样本梯度张量。')
figure(os.path.join(RES, 'code_dp_small.png'), 13.0,
       '图3  DP-SGD 的逐样本裁剪与高斯噪声')
para('裁剪后，代码对四个参数矩阵的梯度和分别加入标准差为 σC 的独立高斯噪声，再除以期望批大小 lot。'
     '这样“梯度和”的敏感度为 C，噪声尺度与敏感度匹配，满足高斯机制的隐私条件；除以期望批大小不改变隐私'
     '预算，只影响优化步长。训练循环使用泊松采样：每个样本以概率 q = lot/n 独立入选，批大小在期望意义下为 '
     'lot，既符合隐私放大的理论假设，也让每条样本被选中的次数服从二项分布。')

heading2('4.4 RDP 矩估计：把噪声换算成 ε')
para('仅有噪声强度还不足以说明隐私水平，需要会计方法把多步更新累积成 (ε, δ)。项目采用 RDP 矩估计：'
     '单步泊松采样 + 高斯机制的 α 阶 Rényi 散度由二项式展开给出上界，多步组合时 RDP 线性相加，最后按 '
     'ε = min_α [T·ε_RDP(α) + log(1/δ)/(α−1)] 转换为 (ε, δ)-差分隐私。实现时全部在对数域用 logsumexp '
     '计算，避免 α 较大时指数上溢。数值校验表明，该实现与对数域数值积分的结果'
     '最大绝对误差为 7.1×10⁻¹⁵，并且在 q=1 时退化为高斯机制的解析解 α/(2σ²)。'
     '图4给出预算换算的核心代码：按阶数 α 计算单步 RDP，再乘以步数并加上 log(1/δ)/(α−1)，取最小值。')
figure(os.path.join(RES, 'code_rdp2.png'), 13.0,
       '图4  RDP 矩估计与隐私预算换算')

heading2('4.5 成员推断攻击')
para('攻击评估遵循影子模型范式：用与目标模型完全相同的训练算法，在 4 个影子训练集上训练影子模型；'
     '每个影子模型自己的训练样本视为“成员”，所有影子模型都没见过的影子留出集视为“非成员”。图5给出'
     '攻击器的拟合过程：对每个影子模型提取真实类别置信度、最大类别置信度、预测熵和是否预测正确 4 维特征，'
     '把成员/非成员特征拼起来训练逻辑回归；同时用真实类别置信度拟合一个阈值攻击器。评估时，把目标模型'
     '在成员集和非成员集上的输出送入攻击器，统计 TPR、FPR、攻击准确率、优势（TPR−FPR）和 AUC。'
     '整个攻击过程只使用影子模型的输出，不接触目标模型的训练数据，符合成员推断的攻击者能力假设。')
figure(os.path.join(RES, 'code_attack_small.png'), 13.0,
       '图5  基于影子模型的成员推断攻击')

heading1('五、实验结果')
heading2('5.1 实验设置')
para('实验平台为 Windows 11、Python 3.13、NumPy/SciPy/scikit-learn，全部计算在 CPU 上完成。数据集为 '
     'MNIST，目标训练集 4 000 条、目标留出集 4 000 条，4 个影子模型各训练 4 000 条、影子留出集 4 000 条，'
     '官方 10 000 条测试集只用于评估分类精度。网络为 784-128-10 的 MLP；普通模型训练 60 轮、学习率 0.1、'
     '批大小 128；DP 模型训练 40 轮、学习率 0.25、期望批大小 250、裁剪阈值 C=2、δ=10⁻⁵。DP 的裁剪阈值与'
     '学习率在独立验证集上由 C∈{2,4,8}、lr∈{0.25,0.5,1.0} 的网格搜索确定，五个预算下均选择 C=2、'
     'lr=0.25。所有指标为 3 个随机种子的均值。')

heading2('5.2 分类效用与成员推断风险')
para('表1汇总了 7 组模型的结果。非私有模型的测试精度为 %s，但训练精度达到 %s，攻击准确率 %s、'
     '攻击优势 %s，逻辑回归攻击的 AUC 为 %s，说明模型输出中确实存在可被利用的成员信号。早停把攻击优势'
     '降到 %s，但这是经验性防御，无法给出最坏情况下的隐私上界。DP-SGD 在 ε=8 时测试精度 %s，仅比非私有'
     '模型低 %s 个百分点，攻击优势降到 %s；ε=2 时测试精度 %s、攻击优势 %s；ε=0.5 时测试精度 %s、'
     '攻击优势 %s。在 ε≤8 的五个预算下，攻击优势均不超过 %s，较非私有模型下降 %s–%s。'
     % (pct(A[0]['test_acc']), pct(A[0]['train_acc']), pct(A[0]['threshold_acc']),
        pct(A[0]['threshold_advantage']), num(A[0]['logistic_auc']),
        pct(A[1]['threshold_advantage']),
        pct(A[2]['test_acc']), num(100 * (A[0]['test_acc'] - A[2]['test_acc']), 1),
        pct(A[2]['threshold_advantage']),
        pct(A[4]['test_acc']), pct(A[4]['threshold_advantage']),
        pct(A[6]['test_acc']), pct(A[6]['threshold_advantage']),
        pct(max(a['threshold_advantage'] for a in A[2:]), 1),
        num(100 * (1 - max(a['threshold_advantage'] for a in A[2:]) / A[0]['threshold_advantage']), 0) + '%',
        num(100 * (1 - min(a['threshold_advantage'] for a in A[2:]) / A[0]['threshold_advantage']), 0) + '%'))

rows = [['模型', '测试精度', '训练精度', '攻击准确率', '攻击优势', 'AUC(LR)', 'ε']]
labels = ['非私有', '非私有+早停', 'DP-SGD', 'DP-SGD', 'DP-SGD', 'DP-SGD', 'DP-SGD']
for i, a in enumerate(A):
    eps = '—' if a['eps'] is None else '%.1f' % a['eps']
    rows.append([labels[i], pct(a['test_acc']), pct(a['train_acc']), pct(a['threshold_acc']),
                 pct(a['threshold_advantage']), num(a['logistic_auc']), eps])
table(rows, [2.1, 2.2, 2.2, 2.4, 2.2, 1.8, 1.7], '表1  分类精度与成员推断攻击结果（3 个随机种子均值）')

para('图6从三个维度展示隐私-效用权衡：左图是测试精度，中图是阈值攻击优势，右图是逻辑回归攻击的 AUC。'
     '随着 ε 从 8 降到 0.5，噪声乘子从 1.34 增大到 15.44，测试精度由 %s 逐步降到 %s，攻击优势由 %s 降到 %s，'
     'AUC 由 %s 回落到接近随机猜测的 %s。值得注意的是，ε=8 时精度只损失 %s 个百分点，攻击优势却下降了 %s，'
     '说明 DP-SGD 在“几乎不牺牲可用性”的区间内就能显著削弱成员信号；ε=2 则提供了更保守的隐私-效用折中。'
     % (pct(A[2]['test_acc']), pct(A[6]['test_acc']), pct(A[2]['threshold_advantage']),
        pct(A[6]['threshold_advantage']), num(A[2]['logistic_auc']), num(A[6]['logistic_auc']),
        num(100 * (A[0]['test_acc'] - A[2]['test_acc']), 1),
        num(100 * (1 - A[2]['threshold_advantage'] / A[0]['threshold_advantage']), 0) + '%'))
figure(os.path.join(RES, 'fig_privacy_utility.png'), 11.8,
       '图6  隐私-效用权衡：测试精度、攻击优势与攻击 AUC')

heading2('5.3 隐私预算')
para('在 q=0.0625、640 步、δ=10⁻⁵ 下，上述五个预算对应的噪声乘子 σ 分别为 1.34、2.24、4.10、7.87、'
     '15.44，RDP 核算的实际 ε 与目标值误差小于 10⁻³；程序中的“隐私预算”页可交互查看 ε-σ 曲线。')

heading1('六、结果分析')
para('第一，保护来自机制而非偶然的 regularization。逐样本裁剪把任意一条记录对梯度和的影响限制在 C 以内，'
     '独立高斯噪声再把这个影响淹没；噪声尺度 σC 与敏感度 C 匹配，因此隐私预算只由 q、σ 和步数决定，与模型'
     '结构、数据分布无关。实验中攻击优势随噪声增强而下降，正是这一机制的直接体现。')
para('第二，隐私与效用存在可解释的权衡。噪声方差与 σ² 成正比，σ 随 ε 减小而增大，因此 ε 越小精度下降越'
     '明显，损失主要集中在 ε≤1 的强隐私区间。ε=8 已能把攻击优势从 %s 压到 %s，同时保持 %s 的测试精度；'
     '对隐私更敏感的场景可选择 ε=2。'
     % (pct(A[0]['threshold_advantage']), pct(A[2]['threshold_advantage']), pct(A[2]['test_acc'])))
para('第三，攻击特征越丰富，风险越容易被放大。逻辑回归攻击同时利用置信度、熵和预测正确性，在非私有模型'
     '上的 AUC 达到 %s，高于单阈值攻击的 %s；DP 模型上两种攻击的 AUC 都回落到 0.51 左右，说明噪声也破坏了'
     '不同特征之间的可利用相关性。' % (num(A[0]['logistic_auc']), num(A[0]['threshold_auc'])))
para('第四，与早停相比，DP-SGD 的优势在于可证明。早停把攻击优势从 %s 降到 %s，但依赖验证集和训练过程，'
     '换一种攻击或数据分布就可能失效；DP-SGD 给出的是对任意攻击者都成立的上界，ε 可在训练前设定。'
     % (pct(A[0]['threshold_advantage']), pct(A[1]['threshold_advantage'])))


heading1('七、总结')
para('本项目围绕大数据分析中的用户隐私保护问题，实现了一个基于 DP-SGD 的隐私保护机器学习系统。系统先用'
     '影子模型和成员推断攻击量化普通模型的训练集泄露，再通过逐样本裁剪、高斯噪声和 RDP 矩估计实现可证明的'
     '隐私保护，并在桌面程序中把训练、攻击、预算计算和对比实验串成完整工作流。在 MNIST 上，非私有模型的'
     '攻击优势为 %s，DP-SGD 在 ε=8、ε=2 时分别把它降到 %s、%s，同时保持 %s、%s 的测试精度；'
     'ε=0.5 时进一步降到 %s。'
     '项目验证了“攻击可视化—防护可证明—权衡可调节”的隐私机器学习教学与研究范式。'
     % (pct(A[0]['threshold_advantage']), pct(A[2]['threshold_advantage']),
        pct(A[4]['threshold_advantage']), pct(A[2]['test_acc']), pct(A[4]['test_acc']),
        pct(A[6]['threshold_advantage'])))

heading1('参考文献')
refs = [
    '[1] Shokri R, Stronati M, Song C, et al. Membership inference attacks against machine learning models[C]'
    '//Proceedings of the 2017 IEEE Symposium on Security and Privacy. 2017: 3-18.',
    '[2] Yeom S, Giacomelli I, Fredrikson M, et al. Privacy risk in machine learning: Analyzing the connection '
    'to overfitting[C]//Proceedings of the 2018 IEEE Computer Security Foundations Symposium. 2018: 268-282.',
    '[3] Abadi M, Chu A, Goodfellow I, et al. Deep learning with differential privacy[C]//Proceedings of the '
    '2016 ACM SIGSAC Conference on Computer and Communications Security. 2016: 308-318.',
    '[4] Dwork C, Roth A. The algorithmic foundations of differential privacy[J]. Foundations and Trends in '
    'Theoretical Computer Science, 2014, 9(3-4): 211-407.',
    '[5] Mironov I. Rényi differential privacy[C]//Proceedings of the 2017 IEEE Computer Security Foundations '
    'Symposium. 2017: 263-275.',
    '[6] Carlini N, Chien S, Nasr M, et al. Membership inference attacks from first principles[C]//Proceedings '
    'of the 2022 IEEE Symposium on Security and Privacy. 2022: 1897-1914.',
]
for ref in refs:
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.75)
    pf.first_line_indent = Cm(-0.75)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.0
    r = p.add_run(ref)
    set_run(r, SONG, 7.5)

doc.save(OUT)
print('saved', OUT)
