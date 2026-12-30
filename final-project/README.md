# DPGuard：基于差分隐私 SGD 的隐私保护机器学习系统

本项目是《大数据分析及隐私保护》课程期末项目。系统先实现成员推断攻击（Membership Inference
Attack），量化普通机器学习模型的训练集泄露；再用 DP-SGD（逐样本梯度裁剪 + 高斯噪声）训练模型，
并用 Rényi 差分隐私（RDP）矩估计把噪声强度换算为隐私预算 ε；最后通过 Tkinter 桌面程序把训练、
攻击、隐私会计和对比实验串成一个可交互的完整流程。

## 目录结构

```
final-project/
├─ app.py                      # 桌面程序入口（Tkinter）
├─ dpguard/
│  ├─ data.py                  # MNIST 读取与成员/非成员/影子数据划分
│  ├─ model.py                 # NumPy 手写 MLP、普通 SGD、DP-SGD
│  ├─ privacy.py               # RDP 单步计算、预算换算、噪声乘子反解
│  ├─ attack.py                # 阈值攻击、逻辑回归攻击、影子模型
│  ├─ experiment.py            # 实验流程与超参数配置
│  └─ __init__.py
├─ data/MNIST/                 # MNIST 的 4 个 idx.gz 文件
├─ data/cifar10/               # CIFAR-10 二进制文件（探索实验用）
├─ results/                    # 实验结果、图表、GUI 截图
│  ├─ results.csv / results.json
│  ├─ seed0.json ~ seed2.json  # 3 个随机种子的原始结果
│  ├─ aggregate.json           # 均值/标准差汇总
│  ├─ fig_privacy_utility.png  # 隐私-效用权衡图
│  ├─ fig_roc.png              # ROC 曲线
│  └─ screenshots/             # 桌面程序真实运行截图
├─ report/                     # 期末项目文档（docx / pdf）
├─ ppt/                        # 8 分钟汇报材料
│  ├─ DPGuard-8分钟汇报.pptx   # 主报告 11 页 + 备用 3 页，含演讲者备注
│  ├─ 汇报稿-8分钟.docx/pdf     # 分页时间、逐字稿、Q&A
│  ├─ DPGuard-程序演示.mp4      # 1 分 33 秒真实屏幕录制（含中文旁白与字幕）
│  ├─ DPGuard-程序演示-静音版.mp4  # 同一画面，无旁白，便于自己配音
│  ├─ demo/                    # 原始录屏与时间戳，便于重新剪辑/配音
│  └─ assets/                  # PPT 专用图表与封面背景
├─ tools/                      # 实验、绘图、文档、PPT 生成脚本
├─ requirements.txt
└─ run_gui.bat
```

## 环境

- Windows 10/11
- Python 3.13（依赖 numpy / scipy / scikit-learn / matplotlib / pillow / pygments）
- 无需 GPU；本项目的全部实验在 CPU 上完成

安装依赖：

```bat
py -3.13 -m pip install -r requirements.txt
```

## 运行桌面程序

双击 `run_gui.bat`，或在命令行执行：

```bat
rem 在克隆后的仓库中进入 final-project 目录后执行
py -3.13 app.py
```

操作流程：

1. 左侧选择训练样本数、隐藏层单元数、普通 SGD / 早停 / DP-SGD，设置学习率、训练轮数；
   DP 模式下再设置目标隐私预算 ε 与裁剪阈值 C。
2. 点击「① 训练目标模型」，右侧「训练监控」实时显示准确率与损失曲线。
3. 点击「② 运行成员推断攻击」，程序训练 4 个影子模型并执行阈值攻击与逻辑回归攻击，
   在「成员推断」页显示 TPR、FPR、攻击优势、AUC、ROC 与置信度分布。
4. 点击「③ 普通 vs DP 对比实验」，在「对比实验」页输出精度-隐私对比柱状图和结果表。
5. 「隐私预算」页可查看 ε-σ 曲线与各目标 ε 对应的噪声乘子。
6. 「导出结果 JSON」保存当前会话结果。

> 默认 n=4000：普通模型训练约 6 秒，DP 模型约 15 秒；对比实验约 1 分钟。
> 若在无图形界面的服务器上运行，只使用 `dpguard` 包和 `tools/` 下的脚本即可。

## 复现实验

以下命令可在任意工作目录执行（脚本按 `__file__` 定位项目根目录）。

```bat
rem 单次完整实验（7 组模型，约 4 分钟）
py -3.13 tools/run_final.py

rem 三个随机种子（可并行执行 0/1/2）
py -3.13 tools/run_seed.py 0 results/seed0.json results/scores
py -3.13 tools/run_seed.py 1 results/seed1.json results/scores
py -3.13 tools/run_seed.py 2 results/seed2.json results/scores

rem 汇总均值/标准差并生成图表
py -3.13 tools/aggregate.py

rem 生成项目文档（需要 python-docx）
py -3.13 tools/make_report.py
```

## 实验设置与主要结果

- 数据：MNIST，目标训练集 4 000 条、目标留出集 4 000 条，4 个影子模型各 4 000 条；
  官方 10 000 条测试集只用于评估分类精度。
- 模型：784-128-10 的 MLP；普通 SGD 60 轮、lr=0.1、batch=128；
  DP-SGD 40 轮、lr=0.25、期望 batch=250、C=2、δ=1e-5。
- 三个随机种子均值：非私有模型测试精度 92.5%、攻击优势 8.9 个百分点；
  DP-SGD 在 ε=8 时测试精度 89.5%、攻击优势 2.7 个百分点；
  ε=2 时 84.0% / 1.8 个百分点；ε=0.5 时 54.4% / 0.7 个百分点。

更完整的实验表、隐私预算和结果分析见 `report/` 下的项目文档。

## 说明

- 所有模型、前向/反向传播、DP-SGD 与 RDP 会计均为 NumPy/SciPy 手写实现，便于逐行检查；
  只有逻辑回归攻击使用了 scikit-learn。
- 代码截图由 `tools/code_shot.py` 从真实源文件渲染，保证文档中的代码与仓库一致。
- 桌面程序截图由 `tools/gui_shot.py` 自动操作真实程序后截取，未使用示意图。
