# -*- coding: utf-8 -*-
"""生成《大数据分析及隐私保护》第4次作业（lesson6）CNN 图像分类实验报告"""
import os
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXED = BASE
OUT = os.path.join(BASE, "report", "generated", "第4次作业-卷积神经网络图像分类.docx")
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


def shade_para(p, color='F2F2F2'):
    ppr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    ppr.append(shd)


def code_block(doc, text, size=9):
    maxc = 86
    lines = []
    for raw in text.rstrip('\n').split('\n'):
        while len(raw) > maxc:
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
    p.add_run().add_picture(path, width=Inches(width_in))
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
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.54)
sec.left_margin = sec.right_margin = Cm(2.6)

st = doc.styles['Normal']
st.font.name = 'Times New Roman'
st.font.size = Pt(12)
st._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# ---------- 封面 ----------
para(doc, '', space_after=0)
para(doc, '四 川 大 学', size=36, align=WD_ALIGN_PARAGRAPH.CENTER, ea='黑体', space_after=4, line=1.2)
para(doc, '网络空间安全学院', size=36, align=WD_ALIGN_PARAGRAPH.CENTER, ea='黑体', space_after=30, line=1.2)
para(doc, '第4次作业：基于卷积神经网络的', size=20, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
     ea='黑体', space_after=2, line=1.3)
para(doc, 'MNIST 与 CIFAR-10 图像分类', size=20, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, ea='黑体',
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
para(doc, '2026 年 11 月 23 日', size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
doc.add_page_break()

# ---------- 实验环境 ----------
h1(doc, '实验环境')
para(doc, '本次作业的 3 个实验均在本机完成，环境配置如表1所示。全部实验在 Windows 命令行下以脚本'
          '方式运行（后台绘图使用 Agg 后端），训练数据为课程压缩包自带的完整 MNIST 与 CIFAR-10 数据集。', indent=True)
tab_no[0] += 1
para(doc, '表1 实验环境', size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, line=1.2)
t = doc.add_table(rows=5, cols=2)
table_borders(t)
env = [('项目', '配置'), ('操作系统', 'Windows 10/11（x64）'),
       ('Python', '3.13.14'),
       ('TensorFlow', '2.21.0（CPU 版，Keras 3.15.1）'),
       ('依赖库', 'NumPy 2.5.2、scikit-image 0.26.0、Matplotlib 3.11.1')]
for i, (a, b) in enumerate(env):
    cell_text(t.rows[i].cells[0], a, bold=(i == 0), align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[i].cells[1], b, bold=(i == 0))
t.columns[0].width = Cm(3.5)
t.columns[1].width = Cm(12.0)
para(doc, '', space_after=0)
para(doc, '版本兼容方法（依照课件《tensorflow 2.x 下运行 1.x 版本的方法》）：三个实验的原始代码均为 '
          'TensorFlow 1.x 图模式写法，统一采用兼容层导入——', indent=True, space_after=2)
code_block(doc, "import tensorflow.compat.v1 as tf\ntf.disable_v2_behavior()")
para(doc, '在此基础上，对已移除的 contrib 组件（L2 正则化器）、tensorflow.examples 数据读取模块以及'
          '具体的逻辑/接口错误逐一修正，详见各实验。', indent=True, space_before=4)

# ============================ 实验 1 ============================
h1(doc, '1、MNIST 手写数字识别（PNG 图片数据集版）')
h2(doc, '1.1 原代码运行结果')
para(doc, '原代码（1-mnist.py）以课堂发放的 mnist.rar 解压后的 32×32 PNG 图片为数据集，搭建 7 层'
          '卷积网络。数据需先解压到 mnist/ 目录；在 TensorFlow 2.21 环境下直接运行，读取完图片后报错：', indent=True)
code_block(doc, """reading the image:mnist/train/0\\59987.png
Traceback (most recent call last):
  File "1-mnist.py", line 50, in <module>
    x = tf.placeholder(tf.float32,[None,w,h,c],name='x')
        ^^^^^^^^^^^^^^
AttributeError: module 'tensorflow' has no attribute 'placeholder'""")

h2(doc, '1.2 问题分析与修改')
for s in ['（1）【修改】tf.placeholder 等 1.x 图模式接口在 TF 2.x 中已移除，按课件方法改用 '
          'tensorflow.compat.v1 并执行 disable_v2_behavior()，原有网络结构代码全部保留。',
          '（2）【修改】tf.contrib.layers.l2_regularizer 随 contrib 模块移除，改为手写等价实现'
          '（scale * tf.nn.l2_loss(w)），三个全连接层的正则项以相同方式加入 losses 集合。',
          '（3）【修正】read_image 按 os.listdir 的返回顺序给类别编号，顺序在不同文件系统上不保证'
          '稳定，存在训练/测试标签错位风险；改为 sorted() 排序后编号。',
          '（4）【修改】plt.show() 在无界面环境无法弹窗，改为保存图片。',
          '（5）【新增】固定随机种子；记录每轮训练/测试损失与准确率并绘制曲线；训练结束后在完整'
          '测试集上评估，并保存 16 张测试样本的预测结果。',
          '（6）【说明】原代码调用 inference(x, False, regularizer) 时 train=False，即训练阶段也没'
          '有启用 dropout（注释中也说明了"最后训练时没有采用 dropout"），本版本保持这一行为不变。']:
    para(doc, s, indent=True, space_after=2)

h2(doc, '1.3 修改后的代码')
code_block(doc, code_file(os.path.join(FIXED, '1-mnist', '1-mnist.py')))

h2(doc, '1.4 运行结果')
code_block(doc, """训练集: (60000, 32, 32, 1) 测试集: (10000, 32, 32, 1)
epoch  1  train loss: 0.4191  train acc: 0.9115
        test  loss: 0.1876  test  acc: 0.9768
epoch  2  train loss: 0.1717  train acc: 0.9762
        test  loss: 0.1312  test  acc: 0.9847
...
epoch  9  train loss: 0.0720  train acc: 0.9906
        test  loss: 0.0775  test  acc: 0.9884
epoch 10  train loss: 0.0674  train acc: 0.9910
        test  loss: 0.0765  test  acc: 0.9867
最终测试集准确率: 0.9867
图片已保存: output/mnist_png_curves.png, output/mnist_png_predictions.png""")
img(doc, os.path.join(FIXED, '1-mnist', 'output', 'mnist_png_curves.png'), 5.9,
    '每轮训练/测试损失与准确率曲线')
img(doc, os.path.join(FIXED, '1-mnist', 'output', 'mnist_png_predictions.png'), 5.9,
    '16 张测试样本的预测结果（全部预测正确）')
tab_no[0] += 1
para(doc, '表2 MNIST-PNG 实验网络结构（7 层，3 个卷积/池化阶段）', size=10.5,
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, line=1.2)
t = doc.add_table(rows=8, cols=3)
table_borders(t)
rows = [['层', '结构', '输出尺寸（单样本）'],
        ['layer1-conv1', '5×5×6 卷积 + ReLU，VALID', '28×28×6'],
        ['layer2-pool1', '2×2 最大池化，步长 2', '14×14×6'],
        ['layer3-conv2', '5×5×16 卷积 + ReLU，VALID', '10×10×16'],
        ['layer4-pool2', '2×2 最大池化，步长 2', '5×5×16'],
        ['layer5-fc1', '400→120 全连接 + ReLU + L2(0.001)', '120'],
        ['layer6-fc2', '120→84 全连接 + ReLU + L2(0.001)', '84'],
        ['layer7-fc3', '84→10 全连接（logits）+ L2(0.001)', '10']]
for i, row in enumerate(rows):
    for j, v in enumerate(row):
        cell_text(t.rows[i].cells[j], v, bold=(i == 0), align=WD_ALIGN_PARAGRAPH.CENTER)

h2(doc, '1.5 结果分析')
for s in ['（1）训练过程：10 个 epoch 中训练损失由 0.419 降至 0.067，测试损失由 0.188 降至 0.077，'
          '测试准确率由 97.68% 提升到 98.67%；训练与测试曲线始终贴合，没有出现过拟合。',
          '（2）收敛速度：第 1 个 epoch 测试准确率就达到 97.68%，第 2 个 epoch 达到 98.47%，说明'
          '本次实验所用的小型卷积网络对 MNIST 这样笔画清晰、类内差异小的数据非常有效；之后提升'
          '缓慢，进入平台期，主要由少数书写极不规范或形近的样本（4/9、3/8、7/1 等）贡献误差。',
          '（3）模型结构：网络为典型的 LeNet 变体（2 个卷积-池化阶段 + 3 层全连接），全部卷积层'
          '不使用全零填充（VALID），特征图逐层缩小；3 个全连接层加入 L2 正则（0.001），抑制权重'
          '过大。输入由 28×28 放大到 32×32 使两次 VALID 卷积后正好得到 5×5 特征图，是原代码的'
          '设计细节。',
          '（4）数据管道：原代码先把 70000 张 PNG 全部读入内存并 resize 到 32×32（float32 约 300MB），'
          '再逐批送入网络，简单直接但内存开销较大；实际工程中应使用 tf.data 或生成器按需读取。']:
    para(doc, s, indent=True, space_after=2)

# ============================ 实验 2 ============================
h1(doc, '2、MNIST 手写数字识别（原始 idx 数据版）')
h2(doc, '2.1 原代码运行结果')
para(doc, '另一版本的 mnist.py 直接读取 MNIST 官方 idx 格式数据，用两层卷积 + 一层 1024 全连接'
          '搭建网络。在 TF 2.21 下第一处报错：', indent=True)
code_block(doc, """Traceback (most recent call last):
  File "mnist.py", line 5, in <module>
    from tensorflow.examples.tutorials.mnist import input_data
ModuleNotFoundError: No module named 'tensorflow.examples'""")
para(doc, 'tensorflow.examples.tutorials.mnist 模块在 TF 2.x 中已从发行包中移除；此外代码中的 '
          'tf.placeholder / tf.Session / tf.initialize_all_variables 等 1.x 接口同样不可用，'
          '权重用标准差为 1 的正态分布初始化，初始损失高达数百，收敛很不稳定。', indent=True)

h2(doc, '2.2 问题分析与修改')
for s in ['（1）【修改】自行实现 MNIST idx 文件解析（gzip + struct），读取 '
          'MNISTdata/ 下 4 个官方数据文件，得到与 input_data 模块一致的 images（归一化到 0~1）'
          '与 one-hot labels，并按原代码的方式实现随机 next_batch。',
          '（2）【修改】改用 tensorflow.compat.v1 兼容运行；initialize_all_variables 更名为 '
          'global_variables_initializer。',
          '（3）【修正】权重由 tf.random_normal（默认标准差 1）改为截断正态 stddev=0.1、偏置改为'
          '常数 0.1——原初始化使初始 logits 幅度极大，交叉熵损失达数百，前若干步都在"纠偏"；'
          '修正后初始损失约 2.0，收敛平稳。',
          '（4）【修正】原代码只在前 256 张测试图片上评估准确率，随机性大；改为同时在完整 10000 '
          '张测试集上评估。',
          '（5）【新增】固定随机种子，记录训练过程损失/准确率曲线，保存 16 张预测示例。']:
    para(doc, s, indent=True, space_after=2)

h2(doc, '2.3 修改后的代码')
code_block(doc, code_file(os.path.join(FIXED, '2-mnist-alt', 'mnist.py')))

h2(doc, '2.4 运行结果')
code_block(doc, """训练集: (60000, 784) 测试集: (10000, 784)
Iter 1280, Minibatch Loss= 0.352520, Training Accuracy= 0.88281
Iter 12800, Minibatch Loss= 0.184744, Training Accuracy= 0.96094
...
Iter 89600, Minibatch Loss= 0.051480, Training Accuracy= 0.98438
Iter 99840, Minibatch Loss= 0.068042, Training Accuracy= 0.98438
Optimization Finished!
Testing Accuracy (前256张): 1.00000
Testing Accuracy (完整10000张): 0.98410
图片已保存: output/mnist_idx_curves.png, output/mnist_idx_predictions.png""")
img(doc, os.path.join(FIXED, '2-mnist-alt', 'output', 'mnist_idx_curves.png'), 5.9,
    '训练过程中的小批量损失与准确率（横轴为累计训练的样本数）')
img(doc, os.path.join(FIXED, '2-mnist-alt', 'output', 'mnist_idx_predictions.png'), 5.9,
    '16 张测试样本的预测结果（全部预测正确）')

h2(doc, '2.5 结果分析')
for s in ['（1）训练量：循环条件 step×batch_size < 100000 意味着总共只训练约 10 万个样本'
          '（781 步 × 128），不足 2 个 epoch，却在完整测试集上达到 98.41% 准确率，说明该网络'
          '（32/64 通道两层卷积 + 1024 全连接 + dropout 0.75）对 MNIST 的表达能力绰绰有余。',
          '（2）损失的波动：小批量损失在 0.02~0.09 之间抖动属于正常现象——每个 batch 只有 128 '
          '个样本且开启 dropout，单批梯度噪声较大；训练准确率稳定在 98% 以上。',
          '（3）初始化的重要性：修正前（stddev=1 初始化）同样的训练量下损失高达数百、准确率仅 '
          '93.07%；修正为 stddev=0.1 的截断正态后，损失降到 0.07 量级、准确率提升到 98.41%。'
          '这一对比直观说明了权重初始化对深层网络训练的影响。',
          '（4）与实验 1 的对比：两个实验在 MNIST 上分别达到 98.67% 与 98.41%，前者网络更小'
          '（6/16 通道）但训练了 10 个 epoch，后者网络更宽（32/64 通道）但只训练了不足 2 个 '
          'epoch；在 MNIST 这类简单任务上，模型容量与训练量的组合都有较大冗余，准确率主要'
          '受少数难样本限制。']:
    para(doc, s, indent=True, space_after=2)

# ============================ 实验 3 ============================
h1(doc, '3、CIFAR-10 图像分类（TensorFlow models 官方教程）')
h2(doc, '3.1 原代码运行结果')
para(doc, '本实验代码为 TensorFlow models 仓库的 CIFAR-10 官方教程（cifar10.py / cifar10_input.py / '
          'cifar10_train.py / cifar10_eval.py），采用 5×5 卷积（64/64 通道）+ LRN + 两层全连接'
          '（384/192）的结构。在 TF 2.21 下直接运行：', indent=True)
code_block(doc, """Traceback (most recent call last):
  File "cifar10_train.py", line 40, in <module>
    FLAGS = tf.app.flags.FLAGS
            ^^^^^^
AttributeError: module 'tensorflow' has no attribute 'app'""")

h2(doc, '3.2 问题分析与修改')
for s in ['（1）【修改】四个脚本统一改用 tensorflow.compat.v1 并 disable_v2_behavior()，'
          'tf.app.flags、tf.get_variable、tf.train.SessionRunHook 等 1.x 接口随兼容层恢复。',
          '（2）【修正】cifar10_train.py 中 tf.contrib.framework.get_or_create_global_step() '
          '在 contrib 移除后不可用，改为 tf.train.get_or_create_global_step()。',
          '（3）【修正】cifar10.py 中 dim = reshape.get_shape()[1].value 依赖 TF1 的 '
          'Dimension.value，TF2 中 get_shape()[1] 已是 int，去掉 .value。',
          '（4）【修改】原代码用 tf.train.MonitoredTrainingSession + StopAtStepHook 训练并在'
          '钩子中保存检查点；在本机（Windows + 中文系统）下其检查点保存会因 GBK/UTF-8 编码异常'
          '崩溃且真实错误被掩盖（UnicodeDecodeError）。改为显式 Session 训练循环 + '
          'tf.train.Saver 保存，训练逻辑（每步一个 batch、按 max_steps 停止、保存含滑动平均的'
          '检查点）与评估流程不变。',
          '（5）【修改】训练步数按 CPU 条件缩减为 2000 步（原默认 100 万步，教程在 GPU 上训练'
          '约 4~5 小时达到 86%），并记录损失曲线；评估在完整 10000 张测试集上进行。',
          '（6）【新增】补充测试样本预测可视化脚本（predict_samples.py），按 cifar10_input 的'
          '流程做中心裁剪 24×24 + 逐图标准化后喂入网络。']:
    para(doc, s, indent=True, space_after=2)

h2(doc, '3.3 修改后的代码（关键部分）')
para(doc, '四个文件中 cifar10_input.py 仅需把 import tensorflow as tf 换成兼容层导入；完整训练'
          '脚本改动如下（cifar10.py 两处接口修正略）：', indent=True)
code_block(doc, """import tensorflow.compat.v1 as tf
tf.disable_v2_behavior()  # 【修改】以 TF1 兼容模式运行
...
global_step = tf.train.get_or_create_global_step()  # 【修改】contrib 已移除
...
# 【修改】显式 Session 训练循环替代 MonitoredTrainingSession
saver = tf.train.Saver(max_to_keep=2)
with tf.Session(config=tf.ConfigProto(
        log_device_placement=FLAGS.log_device_placement)) as sess:
  sess.run(tf.global_variables_initializer())
  coord = tf.train.Coordinator()
  threads = tf.train.start_queue_runners(sess=sess, coord=coord)
  try:
    for step in range(1, FLAGS.max_steps + 1):
      start_time = time.time()
      _, loss_value = sess.run([train_op, loss])
      duration = time.time() - start_time
      if step % FLAGS.log_frequency == 0:
        examples_per_sec = FLAGS.batch_size / duration
        sec_per_batch = float(duration)
        print('%s: step %d, loss = %.2f (%.1f examples/sec; %.3f sec/batch)'
              % (datetime.now(), step, loss_value,
                 examples_per_sec, sec_per_batch))
  finally:
    coord.request_stop()
    coord.join(threads)
  checkpoint_path = saver.save(sess, os.path.join(FLAGS.train_dir, 'model.ckpt'),
                               global_step=global_step)""")

h2(doc, '3.4 运行结果')
code_block(doc, """2026-11-23 14:14:56: step 1930, loss = 1.63 (3730.2 examples/sec; 0.034 sec/batch)
2026-11-23 14:14:58: step 1950, loss = 1.82 (3099.5 examples/sec; 0.041 sec/batch)
2026-11-23 14:14:59: step 1970, loss = 1.74 (3713.9 examples/sec; 0.034 sec/batch)
2026-11-23 14:15:00: step 2000, loss = 1.55 (2826.1 examples/sec; 0.045 sec/batch)
模型已保存: ./train_out\\model.ckpt-2000
2026-11-23 14:18:46: precision @ 1 = 0.700
前 128 张测试图片准确率: 0.6953""")
img(doc, os.path.join(FIXED, '3-cifar', 'output', 'cifar10_loss_curve.png'), 5.4,
    'CIFAR-10 训练损失曲线（每 100 步记录一次，2000 步）')
img(doc, os.path.join(FIXED, '3-cifar', 'output', 'cifar10_predictions.png'), 6.2,
    '测试集前 16 张图片的预测结果（绿色为预测正确，红色为错误）')
para(doc, '训练 2000 步（约 7.8 个 epoch）后，损失由 4.67 降至 1.55；用评估脚本在完整 10000 张'
          '测试集上得到 precision @ 1 = 70.0%。图6 中 16 张样本预测正确 8 张，错例集中在船/汽车、'
          '鹿/蛙等外观相近类别，与前 128 张 69.53% 的准确率一致。', indent=True)

h2(doc, '3.5 结果分析')
for s in ['（1）损失曲线：训练损失从 4.67 平滑下降至 1.55，没有发散或震荡，说明学习率 0.1 + '
          '指数衰减、SGD + 滑动平均的组合在本机 CPU 上稳定有效；每步约 0.034 秒（3700 样本/秒），'
          '2000 步约 70 秒完成训练。',
          '（2）准确率水平：2000 步（约 7.8 个 epoch）达到 70.0%，属于该模型的正常早期水平——'
          '教程报告在 GPU 上训练 10 万步（256 个 epoch）才能达到约 86%。CIFAR-10 的类内差异大、'
          '背景复杂，比 MNIST 困难得多，需要更长的训练与数据增强（随机裁剪、翻转）才能充分收敛。',
          '（3）与 MNIST 的对比：同样使用卷积网络，MNIST 在 2 个 epoch 内即可超过 98%，而 '
          'CIFAR-10 训练 8 个 epoch 仅 70%，直观体现了任务复杂度（10 类自然图像 vs 10 类'
          '规整手写数字）对模型性能的影响。',
          '（4）工程问题：官方教程为 GPU 时代的分布式训练流程设计（队列读取、MonitoredTraining'
          'Session、检查点钩子），在 Windows 中文环境 + CPU 上直接运行会遇到编码与兼容性问题；'
          '本次通过兼容层与显式训练循环使其在普通 PC 上完整跑通，训练速度约 3700 样本/秒，'
          '为后续在有限算力下复现经典模型提供了可行路径。']:
    para(doc, s, indent=True, space_after=2)

# ============================ 汇总 ============================
h1(doc, '实验总结')
tab_no[0] += 1
para(doc, '表3 三个实验的结果汇总', size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, line=1.2)
t = doc.add_table(rows=4, cols=5)
table_borders(t)
rows = [['实验', '数据集', '模型', '训练配置', '测试准确率'],
        ['1 MNIST-PNG', '60000/10000 张，32×32', '7 层 CNN（6/16 通道）', 'Adam 1e-3，10 epoch', '98.67%'],
        ['2 MNIST-idx', '60000/10000 张，28×28', 'CNN（32/64 通道）+FC1024', 'Adam 1e-3，约 1.6 epoch', '98.41%'],
        ['3 CIFAR-10', '50000/10000 张，24×24 裁剪', 'conv64/64+LRN+FC384/192', 'SGD 0.1 衰减，2000 步', '70.0%']]
for i, row in enumerate(rows):
    for j, v in enumerate(row):
        cell_text(t.rows[i].cells[j], v, bold=(i == 0),
                  align=WD_ALIGN_PARAGRAPH.CENTER if j == 0 else WD_ALIGN_PARAGRAPH.LEFT)
for r in t.rows:
    for j, w in enumerate([Cm(2.6), Cm(3.6), Cm(4.2), Cm(3.3), Cm(2.3)]):
        r.cells[j].width = w
para(doc, '', space_after=2)
for s in ['本次作业完成了三个卷积神经网络图像分类实验：MNIST 的 PNG 数据集版本与原始 idx 数据版本'
          '均达到 98% 以上的测试准确率，CIFAR-10 官方教程模型在缩减训练步数的情况下达到 70%。',
          '（1）版本兼容：三个实验原始代码均为 TF 1.x 写法，通过 tensorflow.compat.v1 + '
          'disable_v2_behavior() 恢复图模式接口；已移除的 contrib 组件（L2 正则化器、'
          'get_or_create_global_step）和 tensorflow.examples 数据模块分别用手写实现与 idx 解析'
          '替代。',
          '（2）代码更正：修复了类别编号依赖 listdir 顺序（实验1）、权重用标准差 1 初始化导致'
          '损失数百（实验2）、Dimension.value 与 MonitoredTrainingSession 检查点在 Windows/中文'
          '环境下的兼容问题（实验3）等。',
          '（3）主要结论：MNIST 上小型 CNN 即可在 2 个 epoch 内达到 98%+，模型容量有明显冗余；'
          'CIFAR-10 则困难得多，2000 步训练达到 70%，需要更长训练与数据增强；卷积网络的特征'
          '提取能力与任务复杂度共同决定最终精度。',
          '（4）收获：掌握了 CNN 的卷积/池化/全连接结构与 dropout、L2 正则、滑动平均等训练技巧，'
          '以及 TF1 代码在 TF2 环境下的兼容迁移方法；同时体会到数据管道（内存全量读取 vs 队列'
          '流式读取）与初始化策略对训练效率的重要影响。']:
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
for r in t.rows:
    for j, w in enumerate([Cm(1.3), Cm(3.2), Cm(9.6), Cm(1.9)]):
        r.cells[j].width = w

doc.save(OUT)
print('saved:', OUT)
print('figs:', fig_no[0], 'tables:', tab_no[0])
