# -*- coding: utf-8 -*-
"""
CH3_kmeans_report.py —— K-means 聚类（可作为课程作业提交版）

与 CH3_kmeans_tf2.py 的区别：
  1. 初始中心改为随机选取 K 个不同样本（原版取前 K 个点，数据有序时会全落在同一簇）；
  2. 空簇保护：某簇没有点时保留原中心，不再出现 0/0 = NaN；
  3. 记录每轮 SSE，输出收敛曲线；
  4. 计算 SSE、轮廓系数（silhouette）、ARI（与真实标签对比）；
  5. 只保存一张汇总图 kmeans_result.png（左：聚类结果，右：收敛曲线）。

算法本身仍是 TensorFlow 图模式手写实现，没有调用 sklearn 的 KMeans。
"""

import os

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import time

import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from sklearn.datasets import make_blobs, make_circles
from sklearn.metrics import silhouette_score, adjusted_rand_score

import tensorflow.compat.v1 as tf

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

tf.disable_v2_behavior()

# ----------------------------- 参数 -----------------------------
DATA_TYPE = "blobs"          # "blobs" 或 "circle"
N = 200
K = 4 if DATA_TYPE == "blobs" else 2
MAX_ITERS = 100
SEED = 42

centers = [(-2, -2), (-2, 1.5), (1.5, -2), (2, 1.5)]

if DATA_TYPE == "circle":
    data, labels = make_circles(n_samples=N, shuffle=True, noise=0.01,
                                factor=0.4, random_state=SEED)
else:
    data, labels = make_blobs(n_samples=N, centers=centers, n_features=2,
                              cluster_std=0.8, shuffle=True, random_state=SEED)

rng = np.random.RandomState(SEED)
init_idx = rng.choice(N, K, replace=False)
init_centroids = data[init_idx].copy()

start = time.time()

# --------------------- K-means 的 TF 图定义 ---------------------
points = tf.Variable(data, dtype=tf.float64)
centroids = tf.Variable(init_centroids, dtype=tf.float64)
cluster_assignments = tf.Variable(tf.zeros([N], dtype=tf.int64))

rep_centroids = tf.reshape(tf.tile(centroids, [N, 1]), [N, K, 2])
rep_points = tf.reshape(tf.tile(points, [1, K]), [N, K, 2])
sum_squares = tf.reduce_sum(tf.square(rep_points - rep_centroids), axis=2)

best_centroids = tf.argmin(sum_squares, 1, output_type=tf.int64)

# 每轮所有样本到其簇中心的最小平方距离之和，即 SSE（inertia）
sse = tf.reduce_sum(tf.reduce_min(sum_squares, axis=1))

did_assignments_change = tf.reduce_any(
    tf.not_equal(best_centroids, cluster_assignments))

# 均值更新；count 为 0 的簇保留旧中心，避免除零
total = tf.unsorted_segment_sum(points, best_centroids, K)
count = tf.unsorted_segment_sum(tf.ones_like(points), best_centroids, K)
candidate = total / tf.maximum(count, 1.0)
means = tf.where(tf.equal(count, 0.0), centroids, candidate)

with tf.control_dependencies([did_assignments_change]):
    do_updates = tf.group(centroids.assign(means),
                          cluster_assignments.assign(best_centroids))

sess = tf.Session()
sess.run(tf.global_variables_initializer())

# ----------------------------- 迭代 -----------------------------
sse_history = []
changed = True
iters = 0
while changed and iters < MAX_ITERS:
    iters += 1
    changed, _, sse_val = sess.run([did_assignments_change, do_updates, sse])
    sse_history.append(float(sse_val))

assignments = sess.run(cluster_assignments)
final_centroids = sess.run(centroids)
elapsed = time.time() - start

# ----------------------------- 评价 -----------------------------
sil = silhouette_score(data, assignments) if 1 < len(set(assignments)) < N else float("nan")
ari = adjusted_rand_score(labels, assignments)
final_sse = float(sum(np.sum((data[assignments == k] - final_centroids[k]) ** 2)
                      for k in range(K)))

print("=" * 56)
print("K-means 聚类结果")
print("=" * 56)
print(f"样本数 N           : {N}")
print(f"簇数 K             : {K}")
print(f"迭代次数           : {iters}（上限 {MAX_ITERS}）")
print(f"用时               : {elapsed:.2f} s")
print(f"最终 SSE           : {final_sse:.2f}")
print(f"轮廓系数 silhouette: {sil:.4f}   （越接近 1 越好，>0.5 已算分明）")
print(f"ARI（对真实标签）  : {ari:.4f}   （1 表示与真实划分完全一致）")
print("最终质心：")
for k in range(K):
    print(f"  簇 {k}: ({final_centroids[k][0]:7.3f}, {final_centroids[k][1]:7.3f})"
          f"   样本数 {int(np.sum(assignments == k))}")
print("=" * 56)

# ----------------------------- 汇总图 -----------------------------
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

ax = axes[0]
ax.scatter(data[:, 0], data[:, 1], c=assignments, cmap="coolwarm",
           s=70, marker="o", alpha=0.85, label="样本")
ax.scatter(final_centroids[:, 0], final_centroids[:, 1], c="black",
           s=260, marker="X", edgecolors="white", linewidths=1.5, label="质心")
ax.set_title(f"K-means 聚类结果（K={K}，{iters} 轮收敛）")
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.legend(loc="best")
ax.grid(alpha=0.3)

ax = axes[1]
ax.plot(range(1, iters + 1), sse_history, marker="o", color="#c0392b")
ax.set_title("SSE 收敛曲线")
ax.set_xlabel("迭代轮次")
ax.set_ylabel("SSE（簇内平方和）")
ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("kmeans_result.png", dpi=150)
plt.show()

print("已保存汇总图：kmeans_result.png")
