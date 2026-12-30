# 第 2 次作业：线性回归与逻辑斯特回归（2026-11-08）

## 实验内容

课程提供 6 个实验目录（梯度下降、一元线性回归、多元线性回归、逻辑回归分类，
以及两个逻辑回归参考实现）。原代码均写于 TensorFlow 1.x / 旧版第三方库时代，
在 TensorFlow 2.21 + Python 3.13 环境下存在大量问题。本作业逐实验完成
**问题分析 → 代码修改 → 运行验证 → 结果分析**。

| 实验 | 目录 | 原代码主要问题 | 修改后实测结果 |
|------|------|----------------|----------------|
| 0 | `0-Gradient_descent/` | 误差函数写成 `(1./2*m)`（运算优先级实际算的是 m/2，误差值放大 m² 倍）；无过程输出 | 修正为 `(1./(2*m))`；4035 次迭代收敛，θ=[0.5158, 0.9699]，J=1.0150，拟合直线 y=0.5158+0.9700x |
| 1 | `1-Univariate_Regression/` | TF 1.x API（placeholder/Session/initialize_all_variables）在 TF 2.x 不可用；日志路径硬编码为原作者 Linux 目录；`plt.show()` 无法出图；散点图与拟合线画在两个 figure | 改用 `tf.compat.v1`；训练 50 轮得 w=2.0125、b=0.1498（真值 2 / 0.2），训练集 MSE=0.1320（与噪声方差 0.4²=0.16 同量级）；逐轮过程图见 `myimages/` |
| 2 | `2-Multivariate_Linear_Regression/` | `tensorflow.contrib.learn` 在 TF 2.x 整体移除；训练循环 `feed_dict={X: i, Y: i}` 把特征喂给了标签；w、b 形状与模型语义不符；特征未标准化，SGD 难收敛；日志路径硬编码 | 按 Keras 接口重写：全部 12 特征 + 标准化 + 8:2 划分；验证集 MSE=22.9174、RMSE=4.7872、MAE=3.1089、R²=0.6875（训练集 R²=0.7397）；特征重要性 LSTAT(−0.399) > DIS(−0.332) > RM(+0.328) |
| 3 | `3-LogisticRegression-classification/` | 注释说预测 (35,85) 代码却用 (35,80)；`axes == None` 触发真值判断告警；`minimize` 未传梯度（退化为 Nelder-Mead）；被注释的决策边界绘图未启用 | 修正并补全：θ=[−25.1613, 0.2062, 0.2015]，nit=25，训练集准确率 89.00%，(35,85) 通过概率 0.3062 |
| 4 | `4-LogisticRegression-reference/` | 手写梯度下降类无最大迭代保护（理论可死循环）；sigmoid 输出未裁剪，log(0) 产生 NaN 告警；随机样本不可复现 | 加 max_iter 保护 + 数值裁剪 + 固定种子；拓展在真实数据 data1.txt（标准化后）上训练：准确率 89.00%、(35,85) 概率 0.3076，与实验 3 的 scipy 结果互相印证 |
| 5 | `5-LogisticRegression-extended/` | `run_line_magic('matplotlib','inline')` 以脚本运行直接 NameError；pandas 废弃选项；`axes == None`；无结果输出 | 删除 IPython 魔法命令并补齐输出：data2.txt（芯片检测，线性不可分）经 6 阶多项式映射到 28 维后配合正则化逻辑回归，λ=0/1/100 训练准确率分别 91.53% / 83.05% / 61.02%，展示过拟合→适中→欠拟合的偏差-方差权衡 |

## 目录结构与运行

脚本会自动切换到自身目录，以下命令可在任意工作目录执行。

```bash
cd homework4-linear-logistic-regression
python 0-Gradient_descent/Gradient_descent.py                    # NumPy 梯度下降
python 1-Univariate_Regression/Univariate_regression.py          # TF 兼容版一元线性回归
python 2-Multivariate_Linear_Regression/Multivariate_Linear_Regression.py   # Keras 波士顿房价
python 3-LogisticRegression-classification/logistic_regression_example1.py # scipy 逻辑回归
python 4-LogisticRegression-reference/LogisticRegression.py      # 手写 LR 类
python 5-LogisticRegression-extended/logistic_regression_2.py    # 多项式+正则化
```

各脚本的结果图保存在各自 `output/`（实验 1 为 `myimages/`），数据文件
（`data1.txt`、`data2.txt`、`data/boston.csv`）随目录提供，无需下载。

## 文件说明

- `*/output/`、`1-Univariate_Regression/myimages/`：实际运行输出的结果图
- `report/第2次作业-线性回归与逻辑斯特回归-陈思妍.pdf`：提交的作业报告
- `tools/make_report.py`：生成提交给课程的 docx 实验报告的辅助脚本
  （脚本内姓名/学号已用占位符代替，输出到 `report/generated/`）
- 实验 1 的 TF 训练日志（`logs/`）为 TensorBoard 事件文件，体积大且可再生，未入库

## 环境

- Python 3.13 / TensorFlow 2.21 (CPU) / Keras 3.15 / scikit-learn 1.9 /
  numpy 2.5 / pandas 2.3 / scipy 1.18 / matplotlib 3.11
- 无界面环境运行请加 `MPLBACKEND=Agg`
