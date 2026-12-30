# BigData Privacy Analysis（大数据分析及隐私保护）

本仓库收录《大数据分析及隐私保护》课程的平时作业与期末项目，按完成时间顺序排列。
内容包括实验代码、运行结果、提交的作业报告，以及期末项目 DPGuard 的完整代码、
实验数据、报告与汇报材料。

| 作业 | 主题 | 关键技术 | 关键结果 | 完成日期 | 报告 |
|------|------|----------|----------|----------|------|
| [第 1 次作业](homework1-kmeans-clustering/) | 数据聚类（K-means） | TensorFlow 图模式手写 K-means、TF2 兼容移植、SSE/轮廓系数/ARI 评估 | 14 轮收敛，轮廓系数 0.6119，ARI 0.9733 | 2026-10-19 | [PDF](homework1-kmeans-clustering/report/第1次作业-数据聚类-陈思妍.pdf) / [DOCX](homework1-kmeans-clustering/report/第1次作业-数据聚类-陈思妍.docx) |
| [第 2 次作业](homework4-linear-logistic-regression/) | 线性回归与逻辑斯特回归 | NumPy 梯度下降、TF compat 兼容、Keras 线性回归、scipy 逻辑回归、正则化 | 波士顿房价 R²=0.6875；录取分类 89.00%；λ=0/1/100 → 91.53%/83.05%/61.02% | 2026-11-08 | [PDF](homework4-linear-logistic-regression/report/第2次作业-线性回归与逻辑斯特回归-陈思妍.pdf) |
| [第 5 次作业](homework5-neural-networks/) | BP 神经网络与 TensorFlow 基础 | 手写 BP、TF1→TF2 兼容、非线性回归、Wine softmax 分类 | BP 误差 0.4960→1.81×10⁻⁵；回归代价约 0.03（噪声下限 0.0242）；Wine 末轮 100% | 2026-11-16 | — |
| [第四次作业](homework4-cnn-image-classification/) | 卷积神经网络图像分类 | TF1 兼容迁移、手写 L2 正则、idx 数据解析、CIFAR-10 官方教程修复 | MNIST-PNG 98.67%、MNIST-idx 98.41%、CIFAR-10 2000 步 70.0% | 2026-11-23 | [DOCX](homework4-cnn-image-classification/report/第4次作业-卷积神经网络图像分类-陈思妍.docx) |
| [第五次作业](homework5-lstm-time-series/) | LSTM 时间序列预测 | contrib/Keras1 迁移至 tf.keras、多输入多输出 LSTM、正弦波回归 | 电力负荷 MAPE 8.57%、多输出 MAPE 13.52%、sin RMSE 0.148 | 2026-11-23 | [DOCX](homework5-lstm-time-series/report/第5次作业-基于LSTM的时间序列预测-陈思妍.docx) |

> 注：作业编号沿用每次提交时的编号，目录名则沿用课程资料/工作目录编号，因此
> `homework4-linear-logistic-regression` 对应提交时的"第 2 次作业"。
> BP 神经网络作业提交时为"第 5 次作业"，其后的 CNN、LSTM 分别编号"第四次""第五次"。

## 期末项目：DPGuard

[final-project/](final-project/) 为课程期末项目《基于差分隐私 SGD 的隐私保护机器学习系统》：
先实现成员推断攻击量化训练集泄露，再用 DP-SGD（逐样本梯度裁剪 + 高斯噪声）训练模型，
并用 Rényi 差分隐私矩估计把噪声强度换算为隐私预算 ε，最后通过 Tkinter 桌面程序把
训练、攻击、隐私会计与对比实验串成完整流程。

三个随机种子的均值结果：非私有模型测试精度 92.5%、攻击优势 8.9 个百分点；DP-SGD 在
ε=8 / 2 / 0.5 时测试精度分别为 89.5% / 84.0% / 54.4%，攻击优势分别为 2.7 / 1.8 / 0.7
个百分点。完整实验表、隐私预算与结果分析见 [项目 README](final-project/README.md) 与
[期末报告](final-project/report/基于差分隐私SGD的隐私保护机器学习系统-陈思妍.pdf)。

## 目录结构

```
├── docs/                                课程资料笔记
│   └── tensorflow-1x-on-2x.md           TF 1.x 代码在 TF 2.x 下的运行方法
├── homework1-kmeans-clustering/         第 1 次作业：K-means 数据聚类
│   └── report/                          提交报告（PDF/DOCX）
├── homework4-linear-logistic-regression/ 第 2 次作业：线性回归与逻辑斯特回归（6 个实验）
│   ├── 0-Gradient_descent/              梯度下降求解一元线性回归（NumPy）
│   ├── 1-Univariate_Regression/         一元线性回归（TensorFlow 兼容版）
│   ├── 2-Multivariate_Linear_Regression/ 多元线性回归（Keras 波士顿房价）
│   ├── 3-LogisticRegression-classification/  逻辑回归分类（scipy.optimize）
│   ├── 4-LogisticRegression-reference/  手写 LogisticRegression 类（NumPy）
│   ├── 5-LogisticRegression-extended/   多项式特征 + 正则化扩展
│   ├── tools/                           实验报告生成辅助脚本
│   └── report/                          提交报告（PDF）
├── homework5-neural-networks/           第 5 次作业：BP 神经网络与 TensorFlow 基础
│   ├── 0-BP/                            手写 2-2-2 BP 网络（纯 Python）
│   ├── 1-Nonlinear/                     TensorFlow 非线性回归（compat 版）
│   ├── 2-Classification_Wines/          Wine 三分类（softmax 回归）
│   └── images/                          终端运行截图
├── homework4-cnn-image-classification/  第四次作业：CNN 图像分类
│   ├── 1-mnist/                         MNIST PNG 数据集版本（LeNet 变体）
│   ├── 2-mnist-alt/                     MNIST 原始 idx 数据版本
│   ├── 3-cifar/                         CIFAR-10 官方教程修复版（含 2000 步检查点）
│   ├── tools/                           实验报告生成辅助脚本
│   └── report/                          提交报告（DOCX）
├── homework5-lstm-time-series/          第五次作业：LSTM 时间序列预测
│   ├── 1-LSTM/                          电力负荷单变量单步预测
│   ├── 2-new-LSTM/                      6 维输入 → 2 维多步输出预测
│   ├── 3-lstm-sin/                      正弦波序列回归
│   ├── tools/                           实验报告生成辅助脚本
│   └── report/                          提交报告（DOCX）
├── final-project/                       期末项目：DPGuard（差分隐私 SGD 隐私保护机器学习系统）
│   ├── app.py / dpguard/                Tkinter 桌面程序与核心模块（数据、模型、隐私会计、攻击）
│   ├── data/                            MNIST 与 CIFAR-10 实验数据
│   ├── results/                         三随机种子结果、图表与 GUI 截图
│   ├── report/                          期末项目报告（DOCX/PDF）
│   ├── ppt/                             8 分钟汇报 PPT、讲稿、演示视频与素材
│   └── tools/                           实验、绘图、文档、PPT 与录屏生成脚本
└── LICENSE                              MIT
```

## 环境要求

- 第 1、2 次作业（K-means、线性/逻辑回归）：Python 3.13+、TensorFlow 2.21 (CPU)、scikit-learn、numpy、pandas、scipy、matplotlib
- 第 5 次作业（BP）：Python 3.9.6、TensorFlow 2.9.3（`tf.compat.v1`）、NumPy 1.26.4、
  protobuf 3.19.6、pandas、scikit-learn、matplotlib（详见该目录 README）
- 第四次作业（CNN）：Python 3.13、TensorFlow 2.21 (CPU)、numpy、scikit-image、Pillow、matplotlib
- 第五次作业（LSTM）：Python 3.13、TensorFlow 2.21 (Keras 3)、pandas、numpy、matplotlib
- 期末项目（DPGuard）：Python 3.13、NumPy、SciPy、scikit-learn、matplotlib、pillow、pygments；
  仅需 CPU（详见 [final-project/README.md](final-project/README.md)）
- 数据文件（`data1.txt`、`data2.txt`、`boston.csv`、`wine.csv`、`elec_load.csv`）与
  聚类/回归的随机数据均随仓库或由脚本生成；期末项目 `final-project/data/` 随仓库提供
  完整 MNIST 与 CIFAR-10 实验数据。CNN 作业的三套数据集由
  `homework4-cnn-image-classification/prepare_data.py` 从 `final-project/data/` 离线生成/复制
  （MNIST PNG 版本由 idx 反色还原，已逐像素核对），无需下载

## 运行方式

各实验入口脚本会自动切换到自身所在目录，以下命令可直接从仓库根目录执行。

```bash
# 第 1 次作业
cd homework1-kmeans-clustering
python CH3_kmeans_tf2.py       # TF 2.x 兼容移植版
python CH3_kmeans_report.py    # 提交版：随机初始中心 + 空簇保护 + 评估指标

# 第 2 次作业（各实验独立运行，结果图保存到各自 output/ 目录）
cd homework4-linear-logistic-regression
python 0-Gradient_descent/Gradient_descent.py
python 1-Univariate_Regression/Univariate_regression.py
python 2-Multivariate_Linear_Regression/Multivariate_Linear_Regression.py
python 3-LogisticRegression-classification/logistic_regression_example1.py
python 4-LogisticRegression-reference/LogisticRegression.py
python 5-LogisticRegression-extended/logistic_regression_2.py
```

第 5 次作业（BP 神经网络）：

```bash
cd homework5-neural-networks
python 0-BP/BP.py
cd 1-Nonlinear && MPLBACKEND=Agg python Nonlinear.py
cd ../2-Classification_Wines && python 2-Classification_Wines.py
```

第四次作业（CNN，先准备数据再运行）：

```bash
cd homework4-cnn-image-classification
python prepare_data.py                      # 从 final-project/data 生成/复制三套实验数据（离线）
python 1-mnist/1-mnist.py
python 2-mnist-alt/mnist.py
python 3-cifar/cifar10_train.py             # 默认 2000 步，检查点保存到 3-cifar/train_out/
python 3-cifar/cifar10_eval.py              # 默认读取 3-cifar/train_out/ 并在完整测试集评估
```

第五次作业（LSTM，数据文件随目录提供）：

```bash
cd homework5-lstm-time-series
python 1-LSTM/LSTM_time_series.py
python 2-new-LSTM/lstm_multi.py
python 3-lstm-sin/lstm_sin.py
```

无界面环境请在运行前设置 `MPLBACKEND=Agg`。

期末项目（DPGuard 桌面程序）：

```bash
cd final-project
pip install -r requirements.txt
python app.py
```

## 说明

- 课程提供的原始示例代码基于 TensorFlow 1.x 编写。第 1、4 次作业与 CNN、LSTM
  作业在 TF 2.21 / Python 3.13 环境下修复；BP 神经网络作业在 Python 3.9 / TF 2.9.3
  下使用 `tf.compat.v1` 运行。各作业 README 中记录了每个实验的**原代码问题
  分析与修改说明**，实测数值均来自实际运行结果。
- 目录名由课程原始目录重命名为 ASCII 形式（如 `3-LogisticRegression-分类` →
  `3-LogisticRegression-classification`），便于跨平台克隆。
- 各作业的 `tools/make_report*.py` 使用占位符姓名/学号，可重新生成占位版 docx 报告，
  输出到对应 `report/generated/` 目录；实际提交的作业报告已随各作业的 `report/` 目录入库，
  期末项目文档在 `final-project/report/` 与 `final-project/ppt/`。
- 课程提供的原始资料、实验要求模板、参考报告及虚拟机环境未入库；本仓库仅收录本人完成的
  代码、报告与项目成果。
- 期末项目 `tools/` 中的脚本均按 `__file__` 定位项目根目录，可从任意工作目录运行；
  `app.py` 与 `dpguard/` 核心包同样以文件位置定位 `data/` 与 `results/`。
- 训练产物随仓库保留以便复现评估：CIFAR-10 检查点 `model.ckpt-2000`（约 8.5 MB）、
  LSTM 权重 `lstm2.weights.h5`（约 95 KB）。
