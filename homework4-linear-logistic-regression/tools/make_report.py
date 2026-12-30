# -*- coding: utf-8 -*-
"""生成《大数据分析及隐私保护》第2次作业实验报告 docx"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXED = BASE
OUT = os.path.join(BASE, "report", "generated", "第2次作业-线性回归与逻辑斯特回归.docx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

fig_no = [0]
tab_no = [0]


def set_font(run, size=12, bold=False, ea='宋体', ascii_f='Times New Roman',
             underline=False, color=None, name_code=False):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.underline = underline
    run.font.name = 'Consolas' if name_code else ascii_f
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    rfonts.set(qn('w:eastAsia'), ea)
    if color:
        run.font.color.rgb = RGBColor(*color)


def para(doc, text, size=12, bold=False, align=None, ea='宋体', space_after=6,
         space_before=0, line=1.5, underline=False, indent=False):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(space_before)
    pf.line_spacing = line
    if indent:
        pf.first_line_indent = Pt(24)
    r = p.add_run(text)
    set_font(r, size=size, bold=bold, ea=ea, underline=underline)
    return p


def h1(doc, text):
    return para(doc, text, size=16, bold=True, space_before=12, space_after=8, line=1.3)


def h2(doc, text):
    return para(doc, text, size=14, bold=True, space_before=8, space_after=6, line=1.3)


def h3(doc, text):
    return para(doc, text, size=12, bold=True, space_before=6, space_after=4, line=1.3)


def shade_para(p, color='F2F2F2'):
    ppr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    ppr.append(shd)


def code_block(doc, text, size=9):
    maxc = 86                       # 9pt Consolas 下版心可容纳的字符数
    lines = []
    for raw in text.rstrip('\n').split('\n'):
        while len(raw) > maxc:      # 超长行折行，续行缩进并保持灰底
            cut = raw.rfind(' ', 40, maxc)
            if cut == -1:
                cut = maxc
            lines.append(raw[:cut])
            raw = '        ' + raw[cut:].lstrip()
        lines.append(raw)
    for line in lines:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.line_spacing = 1.0
        pf.left_indent = Pt(6)
        r = p.add_run(line if line else ' ')
        set_font(r, size=size, ea='宋体', name_code=True)
        shade_para(p)


def img(doc, path, width_in, caption=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=__import__('docx.shared', fromlist=['Inches']).Inches(width_in))
    if caption:
        fig_no[0] += 1
        para(doc, '图%d %s' % (fig_no[0], caption), size=10.5,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8, line=1.2)


def code_file(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def table_borders(tbl):
    tbl.style = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER


def cell_text(cell, text, size=10.5, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.paragraphs[0].text = ''
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    set_font(r, size=size, bold=bold)


# ============================ 文档 ============================
doc = Document()
# A4 页面
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.54)
sec.left_margin = sec.right_margin = Cm(2.6)

# 默认样式
st = doc.styles['Normal']
st.font.name = 'Times New Roman'
st.font.size = Pt(12)
st._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# ---------- 封面 ----------
para(doc, '', space_after=0)
para(doc, '四 川 大 学', size=36, align=WD_ALIGN_PARAGRAPH.CENTER, ea='黑体', space_after=4, line=1.2)
para(doc, '网络空间安全学院', size=36, align=WD_ALIGN_PARAGRAPH.CENTER, ea='黑体', space_after=30, line=1.2)
para(doc, '第2次作业：线性回归与逻辑斯特回归', size=20, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
     ea='黑体', space_after=2, line=1.3)
para(doc, '的实现与结果分析', size=20, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, ea='黑体',
     space_after=48, line=1.3)

info = [('姓        名：', '〈姓名〉'), ('学        号：', '〈学号〉'),
        ('学        院：', '网络空间安全学院'), ('课程名称：', '大数据分析及隐私保护'),
        ('任课教师：', '杨        进')]
for k, v in info:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.line_spacing = 1.4
    r1 = p.add_run(k)
    set_font(r1, size=16, ea='黑体')
    r2 = p.add_run('  ' + v + '  ')
    set_font(r2, size=16, ea='黑体', underline=True)

para(doc, '', space_after=20)
para(doc, '2026 年 11 月 8 日', size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
doc.add_page_break()

# ---------- 实验环境 ----------
h1(doc, '实验环境')
para(doc, '本次作业的 6 个实验均在本机完成，环境配置如表1所示。实验代码在课件原始代码基础上进行'
          '修改与更正，全部在 Windows 命令行下以脚本方式运行通过（matplotlib 使用 Agg 后端出图）。', indent=True)
tab_no[0] += 1
para(doc, '表1 实验环境', size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, line=1.2)
t = doc.add_table(rows=5, cols=2)
table_borders(t)
env = [('项目', '配置'), ('操作系统', 'Windows 10/11（x64）'),
       ('Python', '3.13.14'),
       ('TensorFlow', '2.21.0（CPU 版，Keras 3.15.1）'),
       ('依赖库', 'NumPy 2.5.2、pandas 2.3.3、Matplotlib 3.11.1、\nSciPy 1.18.1、scikit-learn 1.9.1、seaborn 0.13.2')]
for i, (a, b) in enumerate(env):
    cell_text(t.rows[i].cells[0], a, bold=(i == 0), align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[i].cells[1], b, bold=(i == 0))
t.columns[0].width = Cm(3.5)
t.columns[1].width = Cm(12.0)
para(doc, '', space_after=0)
para(doc, '版本兼容问题的总体处理方法（依照课件《tensorflow 2.x 下运行 1.x 版本的方法》）：'
          '对 TensorFlow 1.x 的图模式代码，采用兼容层导入——', indent=True, space_after=2)
code_block(doc, "import tensorflow.compat.v1 as tf\ntf.disable_v2_behavior()")
para(doc, '使 tf.placeholder、tf.Session 等原接口无需大改即可运行；对已彻底移除的模块'
          '（如 tensorflow.contrib），以及原代码本身的逻辑错误，则按各实验的具体情况修改，详见各节。',
     indent=True, space_before=4)

# ============================ 实验 0 ============================
h1(doc, '0、梯度下降（Gradient_descent）')
h2(doc, '0.1 原代码运行结果')
para(doc, '原代码用纯 NumPy 实现批量梯度下降拟合直线 y=θ₀+θ₁x，可以直接运行，输出：', indent=True)
code_block(doc, """optimal:
 [[0.51583286]
 [0.96992163]]
The Error-function: 405.9849624932405""")
para(doc, '参数收敛结果正常，但"误差值"高达 405.98，与数据规模明显不符（20 个点、残差量级为个位数，'
          '平方和平均后应在 1 左右），说明误差函数计算有误。', indent=True)

h2(doc, '0.2 问题分析与修改')
for s in ['（1）【更正】error_function 中写作 (1./2*m)。由于 Python 运算符优先级，该式等价于 m/2 而'
          '不是 1/(2m)，本例中恰把误差放大了 400 倍（m=20，405.98 = 1.015×400）。正确写法应为'
          ' (1./(2*m))。',
          '（2）【新增】原 while 循环无任何过程输出，增加迭代计数与每 500 次打印一次 theta、梯度，'
          '便于观察收敛过程。',
          '（3）【新增】记录每轮损失值 J，绘制"损失收敛曲线 + 拟合效果图"，并把 plt.show() 改为'
          '保存图片（脚本环境无窗口）。',
          '（4）【新增】输出最终模型表达式 y=θ₀+θ₁x。']:
    para(doc, s, indent=True, space_after=2)

h2(doc, '0.3 修改后的代码')
code_block(doc, code_file(os.path.join(FIXED, '0-Gradient_descent', 'Gradient_descent.py')))

h2(doc, '0.4 运行结果')
code_block(doc, """迭代   500 次: theta = [0.667036 0.95884 ], 梯度 = [ 0.03485808 -0.00255469]
迭代  1000 次: theta = [0.563504 0.966428], 梯度 = [ 0.01099673 -0.00080593]
迭代  1500 次: theta = [0.530842 0.968822], 梯度 = [ 0.00346916 -0.00025425]
迭代  2000 次: theta = [0.520538 0.969577], 梯度 = [ 1.09442e-03 -8.02100e-05]
迭代  2500 次: theta = [0.517288 0.969815], 梯度 = [ 3.4526e-04 -2.5300e-05]
迭代  3000 次: theta = [0.516262 0.96989 ], 梯度 = [ 1.0892e-04 -7.9800e-06]
迭代  3500 次: theta = [0.515939 0.969914], 梯度 = [ 3.436e-05 -2.520e-06]
迭代  4000 次: theta = [0.515837 0.969921], 梯度 = [ 1.084e-05 -7.900e-07]
总共迭代了 4035 次
optimal:
 [[0.51583286]
 [0.96992163]]
The Error-function: 1.0149624062331013
最终模型: y = 0.515833 + 0.969922 * x
图片已保存: output/loss_curve.png""")
img(doc, os.path.join(FIXED, '0-Gradient_descent', 'output', 'loss_curve.png'), 5.9,
    '梯度下降损失收敛曲线（左）与直线拟合结果（右）')

h2(doc, '0.5 结果分析')
for s in ['（1）收敛过程：梯度从初始的 [0.0877, -0.0064] 逐步减小到 [1.08e-05, -7.9e-07]，全部分量'
          '小于 1e-5 阈值时停止，共迭代 4035 次；损失 J 由 1.350 单调下降至 1.015，符合梯度下降'
          '对凸目标函数单调收敛的性质。',
          '（2）参数演化：θ₀ 从 0.896 逐渐下降到 0.516，θ₁ 从 0.942 逐渐上升到 0.970，两个参数'
          '最终稳定，说明学习率 α=0.01 在本问题上既不发散也不收敛过慢。',
          '（3）最终模型：y = 0.515833 + 0.969922·x。斜率 θ₁≈0.97 非常接近 1，说明 x 与 y 几乎'
          '是 1:1 的线性关系；截距 θ₀≈0.52 是很小的偏移量，与数据生成规律相符。',
          '（4）误差值：修正优先级 bug 后 J(θ)=1.014962（其两倍即均方误差 MSE≈2.03），原代码输出的'
          ' 405.98 正是它的 400 倍。该实验说明矩阵求和式中"分子 1、分母 2m"的写法必须用括号保证'
          '优先级，否则极易出现隐蔽的数值错误。']:
    para(doc, s, indent=True, space_after=2)

# ============================ 实验 1 ============================
h1(doc, '1、一元线性回归（TensorFlow）')
h2(doc, '1.1 原代码运行结果')
para(doc, '原代码基于 TensorFlow 1.x 图模式接口编写。在 TensorFlow 2.21 环境下运行，第一处报错：', indent=True)
code_block(doc, """Traceback (most recent call last):
  File "Univariate_regression.py", line 21, in <module>
    X = tf.placeholder("float", name="X")
        ^^^^^^^^^^^^^^
AttributeError: module 'tensorflow' has no attribute 'placeholder'""")
para(doc, '即 TF2.x 已移除 tf.placeholder、tf.Session、tf.train.GradientDescentOptimizer、'
          'tf.initialize_all_variables 等 1.x 接口，代码无法运行。', indent=True)

h2(doc, '1.2 问题分析与修改')
for s in ['（1）【修改】按课件方法改用兼容层：import tensorflow.compat.v1 as tf 并执行 '
          'tf.disable_v2_behavior()，原有图模式写法全部保留，改动最小。',
          '（2）【修改】tf.initialize_all_variables() 在 1.x 后期即已更名为 '
          'tf.global_variables_initializer()，一并替换（兼容层中旧名已弃用）。',
          '（3）【修改】原代码把计算图与事件日志写到 /home/ubuntu/linear（原作者的 Linux 目录），'
          '本机不存在，改为当前目录下 ./logs/linear。',
          '（4）【修改】脚本方式运行时 plt.show() 无法弹窗，数据散点图与最终拟合图均改为 '
          'plt.savefig() 保存；结尾散点图与拟合直线原来画在两个不同 figure 上（先 scatter 再新建 '
          'figure），已合并到同一张图便于对比。',
          '（5）【新增】固定随机种子（np.random.seed(42)）保证可复现；训练结束后计算整个训练集的'
          ' MSE，并对 3 个测试点做预测，量化拟合效果。']:
    para(doc, s, indent=True, space_after=2)

h2(doc, '1.3 修改后的代码')
code_block(doc, code_file(os.path.join(FIXED, '1-Univariate_Regression', 'Univariate_regression.py')))

h2(doc, '1.4 运行结果')
code_block(doc, """w = 2.0125468
b = 0.14979264
训练集 MSE = 0.1320
x = -0.5  预测 y = -0.8565  期望 y = -0.8000  误差 = 0.0565
x = +0.0  预测 y = 0.1498   期望 y = 0.2000  误差 = 0.0502
x = +0.5  预测 y = 1.1561   期望 y = 1.2000  误差 = 0.0439
图片已保存到 ./myimages/（共50轮 + 最终结果）""")
img(doc, os.path.join(FIXED, '1-Univariate_Regression', 'myimages', 'line-end.png'), 4.6,
    '训练 50 轮后的拟合结果（蓝线为拟合直线，黄线为真实关系 y=2x+0.2）')
para(doc, '训练过程中每轮保存一张拟合过程图（myimages/line0.png ~ line49.png），可逐帧观察直线从'
          '初始位置 w=-1、b=-2 逐步旋转平移到数据中心的完整收敛动画。', indent=True)

h2(doc, '1.5 结果分析')
for s in ['（1）参数恢复：真实关系为 y=2x+0.2+噪声（噪声标准差 0.4），训练 50 轮后学到 w=2.0125、'
          'b=0.1498，与真值 2 和 0.2 非常接近；初始值为 w=-1、b=-2，说明梯度下降成功把参数从远离'
          '最优值的位置优化到位。',
          '（2）误差水平：训练集 MSE=0.132，与噪声方差 0.4²=0.16 同量级，说明模型已把可解释的'
          '偏差基本学完，剩余误差主要来自随机噪声；3 个测试点误差均不超过 0.057，泛化能力良好。',
          '（3）学习率与训练量：学习率 0.005、每轮对 101 个样本逐点更新，共 5050 次梯度更新；'
          '从逐轮过程图看，前 10 轮直线快速靠拢数据中心，之后缓慢微调，过程平稳无震荡。',
          '（4）兼容层方案的评价：借助 tensorflow.compat.v1 可以几乎不改动地运行 1.x 代码，适合'
          '复现旧实验；但新项目应直接采用 TF2/Keras 的即时执行写法（如实验 2）。']:
    para(doc, s, indent=True, space_after=2)

# ============================ 实验 2 ============================
h1(doc, '2、多元线性回归（波士顿房价）')
h2(doc, '2.1 原代码运行结果')
code_block(doc, """Traceback (most recent call last):
  File "Multivariate_Linear_Regression.py", line 3, in <module>
    import tensorflow.contrib.learn as skflow
ModuleNotFoundError: No module named 'tensorflow.contrib'""")
para(doc, 'tensorflow.contrib 模块在 TF 2.0 中即被废弃、2.x 后期版本中彻底移除，代码在 import 阶段'
          '即失败，即使绕过该行，后续的 tf.placeholder/tf.Session 等接口同样不可用。此外逐行检查'
          '还发现以下问题：', indent=True)
for s in ['（1）训练循环中 sess.run(cost, feed_dict={X: i, Y: i}) 把特征向量 i 同时喂给了标签 Y'
          '（应为 Y: j），损失计算完全错误；',
          '（2）w、b 均定义为长度 2 的向量，tf.multiply(X, w) 对两个样本特征做逐元素乘，模型语义'
          '混乱（多元线性回归应为 w·x+b 的内积形式）；',
          '（3）特征未做标准化，INDUS（2~28）与 AGE（2.9~100）量纲大、与学习率不匹配，SGD 难以'
          '稳定收敛；',
          '（4）日志路径 /home/bonnin/linear2 为原作者 Linux 目录，本机不存在；',
          '（5）每轮打印的 cost1 累加公式分母硬编码 506.00，与实际累加次数不匹配。']:
    para(doc, s, indent=True, space_after=2)

h2(doc, '2.2 修改方案')
for s in ['（1）【重写】按 TensorFlow 2.x 的 Keras 接口重写模型：单个 Dense(1) 层即线性回归 '
          'y=w·x+b，Adam 优化器（学习率 0.01），MSE 损失，逻辑与原代码一致但接口全部现代化；',
          '（2）【修正】CSV 列名含空格（如 " ZN "），读取后统一 strip；',
          '（3）【新增】特征与标签做 Z-score 标准化，按 8:2 划分训练集（404 条）与验证集（102 条）；'
          '原代码只取 INDUS、AGE 两个特征，本版本扩展到全部 12 个特征预测 MEDV，并另做特征子集'
          '对比实验；',
          '（4）【新增】完整的评估体系：MSE、RMSE、MAE、R²，损失曲线、残差图、特征重要性图；',
          '（5）【保留】原代码"7 个特征与房价散点图"的数据观察部分。']:
    para(doc, s, indent=True, space_after=2)

h2(doc, '2.3 修改后的代码')
code_block(doc, code_file(os.path.join(FIXED, '2-Multivariate_Linear_Regression',
                                       'Multivariate_Linear_Regression.py')))

h2(doc, '2.4 运行结果')
img(doc, os.path.join(FIXED, '2-Multivariate_Linear_Regression', 'output', 'boston_scatter.png'),
    4.2, '7 个特征与房价 MEDV 的散点图（沿用原代码所选特征，其中 RM 的正相关趋势最明显）')
code_block(doc, """训练集: 404 条, 验证集: 102 条, 特征数: 12

验证集指标: MSE=22.9174  RMSE=4.7872  MAE=3.1089  R2=0.6875
训练集 R2=0.7397

标准化后的权重(按重要性排序):
  LSTAT    w = -0.3988      DIS      w = -0.3320      RM       w = +0.3275
  NOX      w = -0.2277      PTRATIO  w = -0.2170      RAD      w = +0.2057
  TAX      w = -0.1915      CRIM     w = -0.1223      CHAS     w = +0.0841
  ZN       w = +0.0742      INDUS    w = +0.0188      AGE      w = -0.0124""")
img(doc, os.path.join(FIXED, '2-Multivariate_Linear_Regression', 'output', 'multivariate_loss.png'),
    4.8, '训练/验证损失曲线：两条曲线同步收敛，15 个 epoch 后趋于平稳')
img(doc, os.path.join(FIXED, '2-Multivariate_Linear_Regression', 'output', 'multivariate_residual.png'),
    4.8, '验证集残差图：残差围绕零值随机分布')
img(doc, os.path.join(FIXED, '2-Multivariate_Linear_Regression', 'output', 'multivariate_importance.png'),
    4.8, '标准化特征权重绝对值排序（蓝=正相关，红=负相关）')
tab_no[0] += 1
para(doc, '表2 特征选择对验证集效果的影响（同一划分与随机种子）', size=10.5,
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, line=1.2)
t = doc.add_table(rows=4, cols=5)
table_borders(t)
head = ['特征组合', 'MSE', 'RMSE', 'MAE', 'R²']
rows = [['INDUS + AGE（原代码特征）', '51.187', '7.155', '5.127', '0.3020'],
        ['RM + AGE（参考报告特征）', '39.946', '6.320', '3.956', '0.4553'],
        ['全部 12 个特征（本版本）', '22.917', '4.787', '3.109', '0.6875']]
for j, h in enumerate(head):
    cell_text(t.rows[0].cells[j], h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
for i, row in enumerate(rows, 1):
    for j, v in enumerate(row):
        cell_text(t.rows[i].cells[j], v, align=WD_ALIGN_PARAGRAPH.CENTER if j else WD_ALIGN_PARAGRAPH.LEFT)

h2(doc, '2.5 结果分析')
for s in ['（1）模型整体表现：全 12 特征线性模型在验证集上 R²=0.6875、RMSE≈4.79（单位：千美元），'
          '训练集 R²=0.7397，两者接近，说明没有明显过拟合；线性模型已达该数据集的合理上限'
          '（房价与特征间存在非线性关系与交互效应，线性模型无法完全解释）。',
          '（2）特征重要性：LSTAT（低收入人口比例，负相关）权重绝对值最大，其次为 DIS（到就业中心'
          '距离，负相关）与 RM（房间数，正相关），符合波士顿房价的常识；原代码选用的 AGE 权重仅'
          ' -0.012，是几乎无贡献的冗余特征。',
          '（3）特征选择对比（表2）：原代码的 INDUS+AGE 组合 R² 仅 0.30，参考报告的 RM+AGE 组合'
          ' R² 为 0.46，全部 12 特征达到 0.69——说明多元回归中"喂什么特征"比模型本身更关键；'
          '同时加入更多特征显著降低了偏差。',
          '（4）训练稳定性：标准化后损失曲线在约 15 个 epoch 内同步收敛，训练/验证损失无分离，'
          '残差围绕零值近似随机分布（高房价区略有低估倾向），满足线性回归的经典假设。']:
    para(doc, s, indent=True, space_after=2)

# ============================ 实验 3 ============================
h1(doc, '3、LogisticRegression-分类（scipy 实现）')
h2(doc, '3.1 原代码运行结果')
para(doc, '原代码用 scipy.optimize.minimize 求解逻辑斯特回归，主体可以运行，输出：', indent=True)
code_block(doc, """Dimensions:  (100, 3)
Cost:
 0.6931471805599453
通过概率
 0.13877653175360272""")
para(doc, '但存在若干问题：①注释写"考试2得分85"，代码实际预测与画图用的却是 80，前后不一致；'
          '②minimize 未传入梯度函数，退化为 Nelder-Mead 单纯形法（不利用梯度信息，收敛慢、精度'
          '一般）；③被注释掉的决策边界绘图代码未启用；④优化器试探极端参数时 log(0) 产生大量 '
          'RuntimeWarning 刷屏；⑤脚本环境下 plt.show() 无法弹窗。', indent=True)

h2(doc, '3.2 问题分析与修改')
for s in ['（1）【更正】预测点统一为 (35, 85)，与注释及决策边界图上标注的红三角一致；',
          '（2）【新增】补充梯度函数 gradient 并通过 jac 参数传给 minimize（BFGS 拟牛顿法），'
          '迭代次数显著减少且结果更精确；',
          '（3）【修正】axes == None 改为 axes is None；',
          '（4）【新增】启用决策边界绘制：在 (x1,x2) 网格上计算 h=σ(θᵀx) 并画 h=0.5 等高线；',
          '（5）【新增】np.errstate 抑制优化器试探极端点时的 log(0) 告警（由 isnan→inf 分支正常'
          '处理），并输出训练集准确率。']:
    para(doc, s, indent=True, space_after=2)

h2(doc, '3.3 修改后的代码')
code_block(doc, code_file(os.path.join(FIXED, '3-LogisticRegression-classification',
                                       'logistic_regression_example1.py')))

h2(doc, '3.4 运行结果')
code_block(doc, """Cost:
 0.6931471805599453
res.x = [-25.16131634   0.2062316    0.20147143]
迭代次数 nit = 25
训练集准确率 = 89.00%
通过概率
 0.30615893687336065
图片已保存: output/logit1_boundary.png""")
img(doc, os.path.join(FIXED, '3-LogisticRegression-classification', 'output', 'logit1_boundary.png'), 5.2,
    '录取数据集的逻辑斯特回归决策边界（蓝线，红三角为预测点 (35,85)）')

h2(doc, '3.5 结果分析')
for s in ['（1）最优参数：θ=[-25.1613, 0.2062, 0.2015]，决策边界方程为 '
          '-25.1613+0.2062×考试1+0.2015×考试2=0，是一条斜率约为 -1.02 的直线，恰将图中的两类'
          '考生分开；两个考试权重接近，说明两门成绩贡献相当。',
          '（2）预测：(35,85) 的通过概率 h=0.3062<0.5，模型判为"不录取"——考试1 仅 35 分，虽'
          '考试2 优秀，加权后仍落在边界左下方；图中红三角位置直观印证了这一判断。',
          '（3）准确率：训练集准确率 89.00%（89/100 正确），错分的 11 个样本均位于决策边界附近的'
          '重叠区，属于特征本身不可完全分的正常现象。',
          '（4）优化器对比：传入解析梯度后 BFGS 仅 25 次迭代收敛，损失 0.2035；原代码的 '
          'Nelder-Mead 无梯度迭代次数更多且 θ₀ 收敛不到 -25.16。逻辑斯特回归损失是凸函数，'
          '提供梯度能同时提升速度与精度。']:
    para(doc, s, indent=True, space_after=2)

# ============================ 实验 4 ============================
h1(doc, '4、LogisticRegression（手写类实现）')
h2(doc, '4.1 原代码运行结果')
para(doc, '原代码在 3 个随机样本上训练手写的 LogisticRegression 类，可以运行：梯度下降迭代约 '
          '4381 次后损失变化小于阈值 1e-5 停止，对新随机样本输出预测类别 0。但存在以下问题：'
          '①未固定随机种子，每次运行结果都不同；②无最大迭代次数保护，理论上可能无限循环；'
          '③逐轮打印损失导致输出极长；④sigmoid 输出未做数值保护，极端参数下 log(0) 会产生'
          '告警；⑤J 为 (1,1) 矩阵，直接 float() 转换在 NumPy 2.x 下会报 TypeError。', indent=True)

h2(doc, '4.2 问题分析与修改')
for s in ['（1）【新增】固定随机种子 np.random.seed(0)，结果可复现；',
          '（2）【新增】构造函数增加 max_iter 最大迭代次数保护（默认 10000）；',
          '（3）【新增】对 sigmoid 输出 clip 到 [1e-12, 1-1e-12]，避免 log(0) 的数值发散；',
          '（4）【修正】J_history.append(float(J)) 改为 float(J.ravel()[0])，兼容 (1,1) 矩阵；',
          '（5）【修改】损失打印降频为每 500 次一次；记录 J 序列用于绘制损失曲线；',
          '（6）【拓展】用该类在实验 3 的真实数据 data1.txt 上训练：原始成绩 30~100 量纲大，'
          '直接训练收敛极慢，先做 Z-score 标准化再训练，并与 scipy 结果交叉验证。']:
    para(doc, s, indent=True, space_after=2)

h2(doc, '4.3 修改后的代码')
code_block(doc, code_file(os.path.join(FIXED, '4-LogisticRegression-reference', 'LogisticRegression.py')))

h2(doc, '4.4 运行结果')
code_block(doc, """训练得到 w =
 [[ 12.93350928]
 [-15.52921999]]
 b = [-0.8554452]
对新样本 [0.05671298 0.27265629] 的预测类别为: 0

========== 拓展：用本类训练真实数据 data1.txt ==========
第1次梯度下降的损失值J：[[0.69314718]]
第500次梯度下降的损失值J：[[0.20420253]]
第1000次梯度下降的损失值J：[[0.20352871]]
共迭代 1103 次
真实数据训练集准确率 = 89.00%
考试1=35分、考试2=85分 的通过概率 = 0.3076（预测类别 0）
图片已保存: output/handmade_logit_loss.png""")
img(doc, os.path.join(FIXED, '4-LogisticRegression-reference', 'output', 'handmade_logit_loss.png'),
    4.8, '手写类在 data1.txt 上的损失下降曲线（J 由 0.693 降至 0.2035）')

h2(doc, '4.5 结果分析')
for s in ['（1）实现正确性交叉验证：手写梯度下降在真实数据上取得 89.00% 训练准确率、(35,85) 通过'
          '概率 0.3076，与实验 3 中 scipy 优化的 89.00%、0.3062 几乎完全一致，两条独立实现路线'
          '相互印证了正确性。',
          '（2）收敛过程：损失由 0.6931（对应全零参数的 ln2）快速降到 0.204 附近，之后缓慢逼近'
          ' 0.2035，共 1103 次迭代，前 500 次完成了绝大部分下降——逻辑斯特回归损失为凸函数，'
          '梯度下降稳定收敛。',
          '（3）特征量纲的影响：真实数据若不做标准化，成绩特征（30~100）使梯度分量巨大，学习率'
          '稍大即发散、稍小则收敛极慢；标准化后 α=0.5 即可稳定收敛，说明特征缩放对基于梯度的'
          '算法至关重要。',
          '（4）工程细节：数值上对 sigmoid 输出加 clip 是 log(0) 防护的简单有效手段；最大迭代'
          '次数保护避免了"阈值过严导致死循环"的工程风险，这些都是原实现中值得吸取的教训。']:
    para(doc, s, indent=True, space_after=2)

# ============================ 实验 5 ============================
h1(doc, '5、LogisticRegression 扩展（正则化）')
h2(doc, '5.1 原代码运行结果')
code_block(doc, """Traceback (most recent call last):
  File "logistic_regression_2.py", line 24, in <module>
    get_ipython().run_line_magic('matplotlib', 'inline')
    ^^^^^^^^^^^
NameError: name 'get_ipython' is not defined""")
para(doc, '原代码由 Jupyter Notebook 导出，第 24 行的 IPython 魔法命令在普通 Python 脚本中不存在，'
          '直接 NameError。此外 pd.set_option("display.notebook_repr_html", False) 在新版 '
          'pandas 中已废弃。', indent=True)

h2(doc, '5.2 问题分析与修改')
for s in ['（1）【修改】删除 get_ipython().run_line_magic(...) 行（脚本环境不需要 %matplotlib '
          'inline），改用 matplotlib.use("Agg") 无界面出图，全部 plt.show() 改为保存图片；',
          '（2）【修改】删除已废弃的 notebook_repr_html 选项；',
          '（3）【修正】axes == None 改为 axes is None；',
          '（4）【新增】保存 4 张结果图（data1 散点、data1 决策边界、data2 散点、三 λ 决策边界'
          '对比），并汇总打印最优参数、(45,85) 通过概率与三个 λ 下的准确率。']:
    para(doc, s, indent=True, space_after=2)

h2(doc, '5.3 修改后的代码')
code_block(doc, code_file(os.path.join(FIXED, '5-LogisticRegression-extended',
                                       'logistic_regression_2.py')))

h2(doc, '5.4 运行结果')
code_block(doc, """Cost:
 0.6931471805599453
Grad:
 [-0.1        -12.0092    -11.2628 ]
res.x = [-25.16131634   0.2062316    0.20147143]
(45, 85) 的通过概率 = 0.7763
data1.txt 训练集准确率 = 89.00%
多项式特征映射后维度:  (118, 28)

不同正则化系数 lambda 的结果：
  lambda = 0       训练准确率 = 91.53%  损失 J = 0.2246
  lambda = 1       训练准确率 = 83.05%  损失 J = 0.5290
  lambda = 100     训练准确率 = 61.02%  损失 J = 0.6865""")
img(doc, os.path.join(FIXED, '5-LogisticRegression-extended', 'output', 'logit2_boundary.png'),
    5.2, 'data1.txt（线性可分数据）的决策边界，(45,85) 通过概率 0.7763，判为录取')
img(doc, os.path.join(FIXED, '5-LogisticRegression-extended', 'output', 'logit2_data2.png'),
    5.2, 'data2.txt（芯片检测数据）：两类样本呈环形交错，线性不可分，需多项式特征映射')
img(doc, os.path.join(FIXED, '5-LogisticRegression-extended', 'output', 'logit2_regularization.png'),
    6.1, '不同正则化系数 λ 下的决策边界（6 阶多项式特征，28 维）')
tab_no[0] += 1
para(doc, '表3 正则化系数 λ 对模型的影响（6 阶多项式特征）', size=10.5,
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, line=1.2)
t = doc.add_table(rows=4, cols=3)
table_borders(t)
for j, h in enumerate(['λ', '训练准确率', '最终损失 J']):
    cell_text(t.rows[0].cells[j], h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
for i, row in enumerate([['0（无正则化）', '91.53%', '0.2246'],
                         ['1（适当正则化）', '83.05%', '0.5290'],
                         ['100（过度正则化）', '61.02%', '0.6865']], 1):
    for j, v in enumerate(row):
        cell_text(t.rows[i].cells[j], v, align=WD_ALIGN_PARAGRAPH.CENTER)

h2(doc, '5.5 结果分析')
for s in ['（1）线性可分数据（data1）：最优参数与实验 3 一致，(45,85) 通过概率 0.7763，训练准确率'
          ' 89.00%，验证了同一方法在不同脚本中的可复现性。',
          '（2）非线性数据（data2）：两类样本环形交错，直接用 x1、x2 无法分开；经 6 阶多项式特征'
          '映射升维到 28 维后，逻辑斯特回归可以学出任意闭合曲线边界——说明逻辑斯特回归虽然名字'
          '带"回归"，配合特征映射后是强大的非线性分类器。',
          '（3）正则化的作用（图11、表3）：λ=0 时边界扭曲不规则、出现孤立小圈，训练准确率虚高到 '
          '91.53%，是典型过拟合；λ=1 时边界平滑且贴合数据整体轮廓，准确率 83.05%，泛化最合理；'
          'λ=100 时正则项主导损失，参数被压得接近 0，边界退化为近似圆形，准确率仅 61.02%，'
          '严重欠拟合。体现了偏差—方差权衡：正则化以略增偏差为代价显著降低方差。',
          '（4）实现细节：正则化梯度中对 θ₀ 补零（np.r_[[[0]], ...]），保证偏置项不参与正则化；'
          'λ 项不除以 2（与损失中的 λ/2m 配对后求导恰好为 λ/m·θ），推导与代码一致。']:
    para(doc, s, indent=True, space_after=2)

# ============================ 总结 ============================
h1(doc, '实验总结')
for s in ['本次作业完成了 6 个实验：梯度下降、一元线性回归（TF 图模式）、多元线性回归（Keras）、'
          '以及三种方式的逻辑斯特回归（scipy 优化、手写梯度下降类、多项式特征+正则化），全部在 '
          'TensorFlow 2.21 / Python 3.13 环境下修改、运行并验证通过。',
          '（1）版本兼容：TF 1.x 图模式代码通过 tensorflow.compat.v1 + disable_v2_behavior() '
          '即可在 TF 2.x 运行（实验 1）；已被移除的 contrib 模块则必须改用 Keras 重写（实验 2）；'
          'Notebook 导出的 %matplotlib 魔法命令在脚本中必须删除（实验 5）。',
          '（2）代码更正：修正了误差函数运算优先级错误 (1./2*m)→(1./(2*m))（实验 0，误差被放大 '
          '400 倍）、特征-标签喂反的 feed_dict 错误与未标准化的训练流程（实验 2）、预测点与注释'
          '不一致 (35,80)→(35,85)（实验 3）等，并补充了随机种子、最大迭代保护、log(0) 数值防护'
          '等工程细节。',
          '（3）实验结论：梯度下降对线性回归（MSE 1.015，4035 次收敛）与逻辑斯特回归（准确率 '
          '89%，1103 次收敛）均稳定收敛；多元回归中特征选择比模型更关键（R² 从 0.30 提升到 '
          '0.69）；逻辑斯特回归配合多项式特征可处理非线性分类，正则化系数 λ 需在过拟合与欠拟合'
          '之间权衡（91.53%→83.05%→61.02%）。',
          '（4）收获与体会：两条独立实现路线（scipy 优化与手写梯度下降）结果相互印证，加深了对'
          '凸优化、梯度下降与数值稳定性的理解；也体会到旧代码复现中"能跑"与"跑对"之间的差距，'
          '修改代码时逐行核对数据流向（如 feed_dict 的 X/Y 对应关系）非常必要。']:
    para(doc, s, indent=True, space_after=4)

# ---------- 评分表 ----------
doc.add_page_break()
para(doc, '成绩：', size=14, bold=True, space_after=6)
para(doc, '评语：', size=14, bold=True, space_after=6)
t = doc.add_table(rows=8, cols=4)
table_borders(t)
head = ['序号', '分数', '分项要求', '得分']
rows = [('1', '选题情况（15分）', '选题科学，正确，对国内外有关现状了解比较全面。有较高的理论意义或实际意义。'),
        ('2', '完成情况（20分）', '能够按时优质完成预定功能及代码实现。所有程序能够正常、稳定运行。'),
        ('3', '难度系数（10分）', '程序难度系数高。实现功能复杂。'),
        ('4', '总体结构（10分）', '实现内容具有较高的创新性或实用性、具有较高的科学性。程序结构合理、完整。'),
        ('5', '实验撰写（25分）', '文档撰写认真仔细。实验内容丰富，代码呈现明确，实验结果充分，实验结果分析准确，结论完整正确，文档格式合理。'),
        ('6', '总体质量（25分）', '具有完整的程序功能，程序中具有复杂的数据结构；不仅完成了规定的任务，而且实现的功能具有创新思路。技术文档完善、全面，排版清晰、简洁，具有很好的写作能力。'),
        ('7', '总分', '', '')]
for j, h in enumerate(head):
    cell_text(t.rows[0].cells[j], h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
for i, row in enumerate(rows, 1):
    for j in range(4):
        v = row[j] if j < len(row) else ''
        cell_text(t.rows[i].cells[j], v,
                  align=WD_ALIGN_PARAGRAPH.CENTER if j != 2 else WD_ALIGN_PARAGRAPH.LEFT)
widths = [Cm(1.3), Cm(3.2), Cm(9.6), Cm(1.9)]
for r in t.rows:
    for j, w in enumerate(widths):
        r.cells[j].width = w

doc.save(OUT)
print('saved:', OUT)
print('figs:', fig_no[0], 'tables:', tab_no[0])
