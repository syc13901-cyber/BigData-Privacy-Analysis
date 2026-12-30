# 第四次作业：基于卷积神经网络的图像分类（2026-11-23）

## 实验内容

课程提供 3 套卷积神经网络示例代码（MNIST-PNG 版本、MNIST-idx 版本、CIFAR-10
官方教程版本），均写于 TensorFlow 1.x 时代。本作业在 TensorFlow 2.21 + Python 3.13
环境下逐实验完成**问题分析 → 代码修改 → 运行验证 → 结果分析**。

| 实验 | 目录 | 原代码主要问题 | 修改后实测结果 |
|------|------|----------------|----------------|
| 1 | `1-mnist/` | TF 1.x 图模式 API；`tf.contrib.layers.l2_regularizer` 随 contrib 移除；`os.listdir` 返回顺序不固定导致类别编号不稳定 | LeNet 变体（2 个卷积-池化阶段 + 3 层全连接 + L2 正则 0.001），10 个 epoch：训练损失 0.419→0.067、训练准确率 91.15%→99.10%，**测试集准确率 98.67%** |
| 2 | `2-mnist-alt/` | `tensorflow.examples.tutorials.mnist` 模块已移除；`tf.initialize_all_variables` 弃用；权重初始化 `stddev=1` 使初始损失高达数百、收敛不稳；原代码只在前 256 张测试 | 改用 `gzip`+`struct` 自行解析 idx 数据；初始化改为 `stddev=0.1` 截断正态（初始损失降至 2.0 量级）；约 10 万样本（<2 个 epoch）训练后**完整 10000 张测试集准确率 98.41%**（前 256 张为 100%，说明难样本集中在后段） |
| 3 | `3-cifar/` | `tf.app` 属性不存在（官方教程 CIFAR-10 代码，5×5 卷积 64/64 + LRN + 全连接 384/192）；`tf.contrib.framework.get_or_create_global_step` 移除；`Dimension.value` 不再需要；`MonitoredTrainingSession` 的 CheckpointSaverHook 在本机（Windows 中文系统）保存检查点时因 GBK/UTF-8 编码异常崩溃且掩盖真实错误 | 统一 `tensorflow.compat.v1`；改用显式 Session 训练循环 + `tf.train.Saver`；训练步数按 CPU 条件缩减为 2000 步（约 7.8 个 epoch，约 70 秒，3700 样本/秒），损失 4.67→1.55；**完整 10000 张测试集 precision@1 = 70.0%**；新增 `predict_samples.py`（按 cifar10_input 的中心裁剪 24×24 + 逐图标准化预处理）生成预测示例图 |

## 目录结构与运行

先准备数据（从仓库内 `final-project/data/` 离线生成/复制，无需下载）：

```bash
cd homework4-cnn-image-classification
python prepare_data.py
```

各实验脚本会自动切换到自身目录：

```bash
# 实验 1：MNIST PNG 数据集版本
python 1-mnist/1-mnist.py

# 实验 2：MNIST 原始 idx 数据版本
python 2-mnist-alt/mnist.py

# 实验 3：CIFAR-10 官方教程版本
python 3-cifar/cifar10_train.py     # 默认 2000 步，检查点保存到 3-cifar/train_out/
python 3-cifar/cifar10_eval.py      # 默认读取 3-cifar/train_out/，完整测试集评估
python 3-cifar/predict_samples.py   # 加载 train_out/model.ckpt-2000 生成预测示例图
```

MNIST PNG 数据由 idx 图像反色（白底黑字）后写成 `1-mnist/mnist/{train,test}/<label>/<index>.png`，
与课程提供的 PNG 数据集逐像素一致。若不运行 `prepare_data.py`，实验 3 仍会在联网时
自动下载原始 CIFAR-10 压缩包；实验 1、2 必须先准备数据。

## 文件说明

- `*/output/`：实际运行输出的曲线图与预测示例图
- `2-mnist-alt/run.log`：实验 2 的完整训练日志（含最终测试准确率）
- `3-cifar/cifar10_loss_log.csv`：实验 3 每步损失记录（损失曲线数据源）
- `3-cifar/train_out/`：2000 步训练后的检查点（`model.ckpt-2000`，约 8.5 MB，
  可直接用于 `cifar10_eval.py` / `predict_samples.py` 复现评估）
- `report/第4次作业-卷积神经网络图像分类-陈思妍.docx`：提交的作业报告
- `prepare_data.py`：从 `final-project/data/` 离线准备三套实验数据
- `tools/make_report4.py`：生成提交给课程的 docx 实验报告辅助脚本
  （姓名/学号已用占位符代替，输出到 `report/generated/`）
- 实验数据不重复入库：`prepare_data.py` 按需生成到 `1-mnist/mnist/`、
  `2-mnist-alt/MNISTdata/`、`3-cifar/cifar10_data/`（均已加入 `.gitignore`）

## 环境

- Python 3.13 / TensorFlow 2.21 (CPU) / numpy 2.5 / scikit-image / Pillow / matplotlib 3.11
- 无界面环境运行请加 `MPLBACKEND=Agg`
