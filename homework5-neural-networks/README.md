# 第 5 次作业：BP 神经网络与 TensorFlow 基础（2026-11-16）

## 实验内容

课程提供 3 个实验目录：手写 BP 神经网络、TensorFlow 非线性回归、Wine 三分类。
其中两个 TensorFlow 脚本写于 TensorFlow 1.x 时代，在 Python 3.9 + TensorFlow 2.9.3
环境下不能直接运行；非线性回归脚本还存在一处测试集切片错误。本作业逐实验完成
**问题分析 → 代码修改 → 运行验证 → 结果分析**。

| 实验 | 目录 | 原代码主要问题 | 修改后实测结果 |
|------|------|----------------|----------------|
| 0 | `0-BP/` | 无外部依赖，原代码可直接运行；但只更新权重，偏置在初始化后固定不变 | 2-2-2 网络训练 10000 次，总误差 0.496045683 → 0.000018102，全程单调下降 |
| 1 | `1-Nonlinear/` | TF 1.x API（placeholder/Session/initialize_all_variables）在 TF 2.x 不可用；测试集切片 `dsY[0:200:260]` 步长写成 260，只取到 1 个样本，代价却除以 60；`model()` 的形参 `hidden_bias1` 未使用，函数体直接引用全局 `b` | 改用 `tf.compat.v1`；修正切片后 60 个测试样本全部参与平均；平均代价从第 1 轮 0.3653 降到 0.02～0.04，接近噪声下限 σ²/2≈0.0242 |
| 2 | `2-Classification_Wines/` | TF 1.x API；`tf.InteractiveSession`、`.eval()`、`reduction_indices` 等写法依赖旧版；标准化在训练/测试划分之前对全量数据 `fit`，存在轻微信息泄漏 | 改用 `tf.compat.v1`；178 样本、12 特征、3 类，140/38 划分，100 轮 full-batch 训练；测试准确率 0.8947～1.0000，末轮 1.0000 |

## 文件说明

| 文件 | 说明 |
|------|------|
| `0-BP/BP.py` | 课程原始代码（纯 Python，未改动）；2-2-2 网络，固定初始权重与偏置，学习率 0.5，迭代 10000 次 |
| `1-Nonlinear/Nonlinear_original.py` | 课程原始代码（存档，TF 2.x 下直接运行会报 `tf.placeholder` 不存在） |
| `1-Nonlinear/Nonlinear.py` | 兼容版：`tensorflow.compat.v1` + `disable_v2_behavior()`；修正测试集切片；其余算法与参数不变 |
| `2-Classification_Wines/2-Classification_Wines_original.py` | 课程原始代码（存档） |
| `2-Classification_Wines/2-Classification_Wines.py` | 兼容版：仅修改导入方式，算法与参数不变 |
| `2-Classification_Wines/data/wine.csv` | Wine 数据集（178 行 × 14 列） |
| `images/terminal_*.png` | 本人终端运行截图（BP、非线性回归两段、Wine 两段），报告中的图即取自这些截图 |
| `0-BP/output/bp_log.txt` | BP 完整训练日志（10000 行，初始权重固定，结果可复现） |
| `0-BP/output/bp_error_selected.csv` | 部分迭代次数的误差汇总 |
| `0-BP/output/bp_error_curve.png` | 根据完整日志绘制的误差曲线（对数纵轴） |
| `1-Nonlinear/output/nonlinear_cost_selected.csv` | 截图中可见 epoch 的平均代价汇总 |
| `2-Classification_Wines/output/wine_accuracy_summary.csv` | Wine 数据集与准确率汇总 |

## 实测结果

> 非线性回归与 Wine 分类的数据生成/打乱未固定随机种子，复跑时数值会有差异；下表与
> 截图均来自本次提交记录。BP 的初始权重固定，结果可完全复现。

### 1. 手写 BP 神经网络

固定初始权重 `[0.15, 0.20, 0.25, 0.30]`、`[0.40, 0.45, 0.50, 0.55]`，隐含层偏置 0.35，
输出层偏置 0.6；输入 `[0.05, 0.10]`，目标 `[0.01, 0.09]`。

| 迭代次数 | 总误差 |
|---------:|-------:|
| 0 | 0.496045683 |
| 1 | 0.483812182 |
| 2 | 0.471328371 |
| 10 | 0.366221008 |
| 100 | 0.021639009 |
| 1000 | 0.000585301 |
| 5000 | 0.000059493 |
| 9000 | 0.000022004 |
| 9999 | 0.000018102 |

误差全程单调下降，前期快、后期慢，符合梯度下降接近极小点时的收敛特征。代码只更新
权重，偏置保持不变；在该学习率（0.5）下训练稳定，没有出现振荡或发散。

### 2. TensorFlow 非线性回归

数据为 `y = 0.4x² + 2x + 0.8 + ε`，`ε ~ N(0, 0.22²)`，260 个样本，前 200 训练、
后 60 测试；网络 1-10-1，隐含层 Sigmoid，输出层线性无偏置，损失 `(ŷ-y)²/2`，
逐样本 SGD，学习率 0.05，训练 99 个 epoch。

| Epoch | 平均代价 | Epoch | 平均代价 |
|------:|---------:|------:|---------:|
| 1 | 0.36526155 | 54 | 0.03339668 |
| 2 | 0.08846211 | 60 | 0.02679948 |
| 3 | 0.0369473 | 70 | 0.02978513 |
| 5 | 0.02560929 | 80 | 0.03255506 |
| 10 | 0.03079291 | 90 | 0.03185846 |
| 15 | 0.0428421 | 99 | 0.03388516 |
| 20 | 0.02939008 | — | — |
| 22 | 0.03726207 | — | — |

前 3 个 epoch 代价从 0.3653 快速降到 0.03695，随后在 0.02～0.04 之间波动。噪声标准差
0.22 对应的理论下限约为 `0.22²/2 ≈ 0.0242`，实际代价已接近该下限，继续训练主要是在
拟合噪声。输出层权重 `ow` 初始化为 0，第一轮隐含层梯度为零，从第二轮起隐含层才
开始有效更新；这不影响最终收敛，但会让初期稍慢。

> 记录说明：终端窗口为 145×47，训练日志分两段截图（第 1～22 轮、第 54～99 轮），
> 第 23～53 轮未保留；`nonlinear_cost_selected.csv` 只收录截图可见的 epoch。

### 3. Wine 三分类

数据集 178 个样本、12 个特征（Alcohol～OD，未使用 Proline）、3 个类别；标准化后用
单层 softmax 回归，交叉熵损失，full-batch 梯度下降，学习率 0.1，100 个 epoch，
每轮 140 训练 / 38 测试。

| 指标 | 数值 |
|------|------|
| 测试样本数 | 38 |
| 观察到的准确率 | 0.8947、0.9211、0.9474、0.9737、1.0000 |
| 对应正确数 | 34、35、36、37、38 / 38 |
| 末轮准确率 | 1.0000 |

38 个测试样本使准确率的分辨率为 1/38≈2.63%，所以准确率的小幅跳动可能只对应 1 个
样本的差异；末轮 1.0 只代表当前划分下全部分对，不能据此认为模型在更大数据上也能
达到 100%。另外，原代码在划分训练/测试集之前对全部数据做 `StandardScaler.fit_transform`，
测试集的均值/方差参与了标准化；由于标准化参数与标签无关，影响有限，但严谨做法应是
先在训练集上 `fit`，再 `transform` 测试集。

## 目录结构与运行

```bash
cd homework5-neural-networks

# 实验 0：手写 BP（无需 TensorFlow）
python 0-BP/BP.py

# 实验 1：非线性回归（兼容版）
cd 1-Nonlinear
MPLBACKEND=Agg python Nonlinear.py

# 实验 2：Wine 分类（必须在脚本目录运行，程序用相对路径读取 data/wine.csv）
cd ../2-Classification_Wines
python 2-Classification_Wines.py
```

无界面环境统一加 `MPLBACKEND=Agg`；此时 `plt.show()` 不会弹窗，只打印训练日志。
BP 脚本会输出 10000 行，建议重定向到文件后查看，例如
`python 0-BP/BP.py > 0-BP/output/bp_log.txt`。

## 环境

- 硬件：MacBook Air（Intel x86_64，支持 AVX2/FMA）
- 系统：macOS 14.6（Darwin 23.6.0）
- Python 3.9.6
- TensorFlow 2.9.3（`tf.compat.v1` + `tf.disable_v2_behavior()`）
- NumPy 1.26.4、protobuf 3.19.6、pandas 2.3.3、scikit-learn 1.6.1、matplotlib 3.9.4

说明：Python 3.9 没有 TensorFlow 1.15 的官方 wheel，因此使用 TF 2.9.3 的 compat.v1
接口复现 TF1 的图/会话行为，具体方法见 [`../docs/tensorflow-1x-on-2x.md`](../docs/tensorflow-1x-on-2x.md)。
安装时需固定 `numpy<2`、`protobuf<3.20`，否则 TF 2.9 导入会失败；新版 `google-auth`
依赖的 `cryptography` 在 Python 3.9 上容易退化为源码编译，建议一并固定版本。
