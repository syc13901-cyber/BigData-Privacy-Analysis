# BigData Privacy Analysis（大数据分析及隐私保护）

本仓库收录《大数据分析及隐私保护》课程的平时作业代码，按完成时间顺序排列。
仓库只包含**实验代码与运行结果**，不含提交给课程的实验报告文档。

| 作业 | 主题 | 关键技术 | 关键结果 | 完成日期 |
|------|------|----------|----------|----------|
| [第 1 次作业](homework1-kmeans-clustering/) | 数据聚类（K-means） | TensorFlow 图模式手写 K-means、TF2 兼容移植、SSE/轮廓系数/ARI 评估 | 14 轮收敛，轮廓系数 0.6119，ARI 0.9733 | 2026-10-19 |
| [第 4 次作业](homework4-linear-logistic-regression/) | 线性回归与逻辑斯特回归 | NumPy 梯度下降、TF compat 兼容、Keras 线性回归、scipy 逻辑回归、正则化 | 波士顿房价 R²=0.6875；录取分类 89.00%；λ=0/1/100 → 91.53%/83.05%/61.02% | 2026-11-08 |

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
└── LICENSE                              MIT
```

## 环境要求

- Python 3.13+
- TensorFlow 2.21 (CPU)、scikit-learn、numpy、pandas、scipy、matplotlib
- 数据文件（`data1.txt`、`data2.txt`、`boston.csv`）与聚类/回归的随机数据均随仓库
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

无界面环境请在运行前设置 `MPLBACKEND=Agg`。

## 说明

- 课程提供的原始示例代码基于 TensorFlow 1.x 编写，在本仓库的环境（TF 2.21 /
  Python 3.13）下无法直接运行。各作业 README 中记录了每个实验的**原代码问题
  分析与修改说明**，实测数值均来自实际运行结果。
- 目录名由课程原始目录重命名为 ASCII 形式（如 `3-LogisticRegression-分类` →
  `3-LogisticRegression-classification`），便于跨平台克隆。
- `homework4/.../tools/make_report.py` 用于生成提交给课程的 docx 报告，报告
  文档本身不入库，脚本内个人信息以占位符代替。
