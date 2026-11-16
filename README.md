# BigData Privacy Analysis（大数据分析及隐私保护）

本仓库收录《大数据分析及隐私保护》课程的平时作业代码，按完成时间顺序排列。
仓库只包含**实验代码与运行结果**，不含提交给课程的实验报告文档。

| 作业 | 主题 | 关键技术 | 关键结果 | 完成日期 |
|------|------|----------|----------|----------|
| [第 1 次作业](homework1-kmeans-clustering/) | 数据聚类（K-means） | TensorFlow 图模式手写 K-means、TF2 兼容移植、SSE/轮廓系数/ARI 评估 | 14 轮收敛，轮廓系数 0.6119，ARI 0.9733 | 2026-10-19 |
| [第 4 次作业](homework4-linear-logistic-regression/) | 线性回归与逻辑斯特回归 | NumPy 梯度下降、TF compat 兼容、Keras 线性回归、scipy 逻辑回归、正则化 | 波士顿房价 R²=0.6875；录取分类 89.00%；λ=0/1/100 → 91.53%/83.05%/61.02% | 2026-11-08 |
| [第 5 次作业](homework5-neural-networks/) | BP 神经网络与 TensorFlow 基础 | 手写 BP、TF1→TF2 兼容、非线性回归、Wine softmax 分类 | BP 误差 0.4960→1.81×10⁻⁵；回归代价约 0.03（噪声下限 0.0242）；Wine 末轮 100% | 2026-11-16 |

## 目录结构

```
├── docs/                                课程资料笔记
│   └── tensorflow-1x-on-2x.md           TF 1.x 代码在 TF 2.x 下的运行方法
├── homework1-kmeans-clustering/         第 1 次作业：K-means 数据聚类
├── homework4-linear-logistic-regression/ 第 4 次作业：线性回归与逻辑斯特回归（6 个实验）
│   ├── 0-Gradient_descent/              梯度下降求解一元线性回归（NumPy）
│   ├── 1-Univariate_Regression/         一元线性回归（TensorFlow 兼容版）
│   ├── 2-Multivariate_Linear_Regression/ 多元线性回归（Keras 波士顿房价）
│   ├── 3-LogisticRegression-classification/  逻辑回归分类（scipy.optimize）
│   ├── 4-LogisticRegression-reference/  手写 LogisticRegression 类（NumPy）
│   ├── 5-LogisticRegression-extended/   多项式特征 + 正则化扩展
│   └── tools/                           实验报告生成辅助脚本
├── homework5-neural-networks/           第 5 次作业：BP 神经网络与 TensorFlow 基础
│   ├── 0-BP/                            手写 2-2-2 BP 网络（纯 Python）
│   ├── 1-Nonlinear/                     TensorFlow 非线性回归（compat 版）
│   ├── 2-Classification_Wines/          Wine 三分类（softmax 回归）
│   └── images/                          终端运行截图
└── LICENSE                              MIT
```

## 环境要求

- 第 1、4 次作业：Python 3.13+、TensorFlow 2.21 (CPU)、scikit-learn、numpy、pandas、scipy、matplotlib
- 第 5 次作业：Python 3.9.6、TensorFlow 2.9.3（`tf.compat.v1`）、NumPy 1.26.4、
  protobuf 3.19.6、pandas、scikit-learn、matplotlib（详见该目录 README）
- 数据文件（`data1.txt`、`data2.txt`、`boston.csv`、`wine.csv`）与聚类/回归的随机数据均随仓库
  或由脚本生成，无需手动下载

## 运行方式

```bash
# 第 1 次作业
cd homework1-kmeans-clustering
python CH3_kmeans_tf2.py       # TF 2.x 兼容移植版
python CH3_kmeans_report.py    # 提交版：随机初始中心 + 空簇保护 + 评估指标

# 第 4 次作业（各实验独立运行，结果图保存到各自 output/ 目录）
cd homework4-linear-logistic-regression
python 0-Gradient_descent/Gradient_descent.py
python 1-Univariate_Regression/Univariate_regression.py
python 2-Multivariate_Linear_Regression/Multivariate_Linear_Regression.py
python 3-LogisticRegression-classification/logistic_regression_example1.py
python 4-LogisticRegression-reference/LogisticRegression.py
python 5-LogisticRegression-extended/logistic_regression_2.py
```

第 5 次作业：

```bash
cd homework5-neural-networks
python 0-BP/BP.py
cd 1-Nonlinear && MPLBACKEND=Agg python Nonlinear.py
cd ../2-Classification_Wines && python 2-Classification_Wines.py
```

无界面环境请在运行前设置 `MPLBACKEND=Agg`。

## 说明

- 课程提供的原始示例代码基于 TensorFlow 1.x 编写。第 1、4 次作业在
  TF 2.21 / Python 3.13 环境下修复；第 5 次作业在 Python 3.9 / TF 2.9.3 下
  使用 `tf.compat.v1` 运行。各作业 README 中记录了每个实验的**原代码问题
  分析与修改说明**，实测数值均来自实际运行结果。
- 目录名由课程原始目录重命名为 ASCII 形式（如 `3-LogisticRegression-分类` →
  `3-LogisticRegression-classification`），便于跨平台克隆。
- `homework4/.../tools/make_report.py` 用于生成提交给课程的 docx 报告，报告
  文档本身不入库，脚本内个人信息以占位符代替。
