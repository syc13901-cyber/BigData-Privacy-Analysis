# 第 1 次作业：数据聚类（K-means，2026-10-19）

## 实验内容

课程提供的 `CH3_kmeans.py` 用 TensorFlow 图模式手写实现了 K-means 聚类
（未调用 sklearn 的 KMeans），在 TensorFlow 2.x 环境下无法直接运行，报错点有两类：

1. **TF 1.x 图模式 API 被移除**：`tf.Session` / `tf.initialize_all_variables` /
   `tf.Variable.initialized_value()` 等在 TF 2.x 中不可用；
2. **依赖模块被删**：`sklearn.datasets.samples_generator` 自 scikit-learn 0.24 起
   已移除。

作业要求修复以上问题并完成聚类实验、分析结果。

## 文件说明

| 文件 | 说明 |
|------|------|
| `CH3_kmeans.py` | 课程原始代码（存档，TF 2.x 下无法直接运行） |
| `CH3_kmeans_tf2.py` | 最小兼容移植版：改用 `tensorflow.compat.v1` 并 `tf.disable_v2_behavior()` 关闭 v2 行为；`samples_generator` 导入改为 `sklearn.datasets`。算法与输出与原版完全一致 |
| `CH3_kmeans_report.py` | 提交版（在移植版基础上的算法改进，见下） |
| `images/` | 实际运行的输出图（`kmeans1-8.png` 为移植版逐轮聚类过程，`kmeans_result.png` 为提交版汇总图） |
| `report/` | 第 1 次作业提交报告（PDF 与 DOCX） |

### 提交版相对移植版的改进

1. **初始中心随机化**：原版取数据集前 K 个点作初始中心，而 `make_blobs(shuffle=False)`
   生成的数据有序时前 K 个点几乎全落在同一簇，迭代初期收敛不良；改为随机选取
   K 个不同样本（固定随机种子保证可复现）。
2. **空簇保护**：某簇没有样本时保留原中心，避免 `bucket_mean` 中出现 0/0 = NaN。
3. **量化评估**：输出 SSE、轮廓系数（silhouette）、ARI（与真实标签对比），并记录
   每轮 SSE 绘制收敛曲线。
4. **汇总图**：只保存一张 `kmeans_result.png`（左：聚类结果，右：SSE 收敛曲线）。

## 实测结果（blobs 数据，N=200，K=4，随机种子 42）

| 指标 | 数值 |
|------|------|
| 迭代次数 | 14（上限 100） |
| 最终 SSE | 216.74 |
| 轮廓系数 | 0.6119（> 0.5，簇间分界清晰） |
| ARI（对真实标签） | 0.9733（与真实划分几乎一致） |

四个最终质心为 (2.098, 1.559)、(1.653, −2.046)、(−2.089, −2.073)、(−2.076, 1.612)，
各簇样本数 51/48/51/50，与预设中心 (2, 1.5)、(1.5, −2)、(−2, −2)、(−2, 1.5) 基本吻合。

## 运行

```bash
cd homework1-kmeans-clustering
python CH3_kmeans_tf2.py      # 移植版：逐轮输出 kmeans1-8.png（有桌面环境会弹窗）
python CH3_kmeans_report.py   # 提交版：输出 kmeans_result.png 与指标
```

## 环境

- Python 3.13 / TensorFlow 2.21 (CPU) / scikit-learn 1.9 / numpy 2.5 / matplotlib 3.11
- 无界面环境运行请加 `MPLBACKEND=Agg` 环境变量（脚本内 `plt.show()` 在 Agg 下自动忽略）
