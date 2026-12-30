# 第五次作业：基于 LSTM 的时间序列预测（2026-11-23）

## 实验内容

课程提供 3 套 LSTM 示例代码（电力负荷单变量预测、多输入多输出预测、正弦波拟合），
原代码基于 TensorFlow 1.x 的 `tf.contrib` 与旧版 Keras 1.x 接口。本作业在
TensorFlow 2.21（Keras 3）+ Python 3.13 环境下完成问题分析与重写。

| 实验 | 目录 | 原代码主要问题 | 修改后实测结果 |
|------|------|----------------|----------------|
| 1 | `1-LSTM/` | `tensorflow.contrib.learn` 已移除；混用 Keras 1.x 接口（`input_dim`/`output_dim`、`nb_epoch`）；pandas `error_bad_lines` 参数已移除 | 统一改用 `tf.keras`，结构不变：LSTM(50)→Dropout(0.2)→LSTM(200)→Dropout(0.2)→Dense(1)，10 个 epoch（验证集 8%）；**测试集 RMSE=13.8598、MAE=10.6414、MAPE=8.57%**，预测曲线准确跟踪每日两次负荷高峰与夜间低谷 |
| 2 | `2-new-LSTM/` | 原代码读取的 `data/dataset_2.csv`（6 输入 + 2 输出共 8 列）在课程压缩包中不存在；`tf.nn.rnn_cell.BasicLSTMCell` 在本机 Keras 3 环境不可用（`BasicLSTMCell is not available with Keras 3`）；测试集标准化用自身均值/方差造成数据泄漏；`time_step` 默认值 15 与常量 20 不一致 | 用 `elec_load.csv` 构造等价 8 列数据（前 6 列输入、后 2 列输出，共 140249 行）；改用 `tf.keras` 重建等价结构：2 层 LSTM(20) + Dense(2)，Adam(0.0006)、批 60、11 个 epoch；标准化统一用训练段统计量；**预测 MAPE=13.52%**（归一化 MSE 0.428→0.073），误差集中在尖峰处（MSE 损失下模型输出条件期望的典型现象） |
| 3 | `3-lstm-sin/` | 依赖 `tf.contrib.rnn`/`tf.contrib.layers`/`tf.contrib.learn` 与 `SKCompat`（contrib 整体移除、Estimator 已废弃） | 用 `tf.keras` 重建等价结构：两层 LSTM（每层 30 个隐藏单元）→ 全连接(1)，MSE 损失、Adagrad(lr=0.1)、10 个 epoch × 312 步 ≈ 3120 步；训练损失 0.0053→0.0008，**测试 MSE=0.0218、RMSE=0.148** |

## 目录结构与运行

脚本会自动切换到自身目录，以下命令可在任意工作目录执行。

```bash
cd homework5-lstm-time-series

python 1-LSTM/LSTM_time_series.py   # 单变量单步预测（5 点窗口）
python 2-new-LSTM/lstm_multi.py     # 6 维输入 → 2 维多步输出
python 3-lstm-sin/lstm_sin.py       # 正弦波序列回归
```

数据文件 `elec_load.csv` 随目录提供（实验 1、2 各自一份，保证目录可独立运行），
无需下载。

## 文件说明

- `*/output/`：实际运行输出的数据预览、归一化、损失曲线与预测对比图
- `*/run.log`：三个实验的完整训练日志（含最终 MAPE/RMSE 指标）
- `2-new-LSTM/output/model/lstm2.weights.h5`：实验 2 训练完成的模型权重（约 95 KB）
- `report/第5次作业-基于LSTM的时间序列预测-陈思妍.docx`：提交的作业报告
- `tools/make_report5.py`：生成提交给课程的 docx 实验报告辅助脚本
  （姓名/学号已用占位符代替，输出到 `report/generated/`）

## 环境

- Python 3.13 / TensorFlow 2.21 (Keras 3) / pandas 2.3 / numpy 2.5 / matplotlib 3.11
- 无界面环境运行请加 `MPLBACKEND=Agg`
