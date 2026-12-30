# -*- coding: utf-8 -*-
# 实验2：多元线性回归（波士顿房价数据集）
# 原代码在 TensorFlow 2.x 环境下无法运行，主要问题：
# 1) import tensorflow.contrib.learn —— contrib 模块在 TF 2.x 中已彻底移除；
# 2) tf.placeholder / tf.Session / tf.initialize_all_variables 等 1.x 图模式接口；
# 3) 日志路径 '/home/bonnin/linear2' 是原作者的 Linux 目录，本机不存在；
# 4) 训练循环中 feed_dict={X: i, Y: i} 把特征向量 i 同时喂给了标签（应为 Y: j）；
# 5) w、b 均为长度 2 的向量，与“两个特征共用一个偏置”的线性模型语义不符；
# 6) 特征未做标准化，INDUS（0~28）与 AGE（20~100）量纲差异大，SGD 难以收敛。
# 本版本按 TensorFlow 2.x 的 Keras 接口重写：
# - 保留原代码“绘制 7 个特征与房价散点图”的数据观察部分；
# - 使用全部 12 个特征预测 MEDV，增加标准化、训练/验证集划分（8:2）；
# - 输出 MSE / RMSE / MAE / R² 指标、损失曲线、残差图与特征重要性图。
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.utils import shuffle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import tensorflow as tf

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

df = pd.read_csv("data/boston.csv", header=0)
df.columns = [c.strip() for c in df.columns]      # 【修正】列名含空格（如 ' ZN '）
print(df.describe())

os.makedirs('output', exist_ok=True)

# ---------- 数据观察：7 个特征与房价 MEDV 的散点图（沿用原代码） ----------
f, ax1 = plt.subplots(figsize=(9, 10))
y = df['MEDV']
for i in range(1, 8):
    number = 420 + i
    ax1.locator_params(nbins=3)
    ax1 = plt.subplot(number)
    plt.title(list(df)[i])
    ax1.scatter(df[df.columns[i]], y)            # Plot a scatter draw of the datapoints
plt.tight_layout(pad=0.4, w_pad=0.5, h_pad=1.0)
plt.savefig('output/boston_scatter.png', dpi=150)
plt.close('all')
print("已保存 7 个特征与 MEDV 的散点图: output/boston_scatter.png\n")

# ---------- 数据准备：全部 12 个特征 → MEDV ----------
X_all = df.drop(columns=['MEDV']).values.astype(float)
y_all = df['MEDV'].values.astype(float).reshape(-1, 1)
feature_names = list(df.columns[:-1])

X_train, X_val, y_train, y_val = train_test_split(
    X_all, y_all, test_size=0.2, random_state=42)          # 【新增】划分训练/验证集
scaler_x = StandardScaler()                                 # 【新增】特征标准化
X_train_s = scaler_x.fit_transform(X_train)
X_val_s = scaler_x.transform(X_val)
scaler_y = StandardScaler()                                 # 【新增】标签标准化
y_train_s = scaler_y.fit_transform(y_train).ravel()
y_val_s = scaler_y.transform(y_val).ravel()
print('训练集: %d 条, 验证集: %d 条, 特征数: %d' % (len(X_train), len(X_val), X_all.shape[1]))

# ---------- 模型：线性回归 y = w·x + b（Keras 实现） ----------
tf.random.set_seed(42)                                      # 【新增】可复现
model = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(X_train_s.shape[1],)),
    tf.keras.layers.Dense(1)                                # 线性层即 w·x + b
])
model.compile(optimizer=tf.keras.optimizers.Adam(0.01),
              loss='mse', metrics=['mae'])
history = model.fit(X_train_s, y_train_s,
                    validation_data=(X_val_s, y_val_s),
                    epochs=150, batch_size=32, verbose=0)

# ---------- 评估（还原到原始量纲后计算指标） ----------
y_pred_val = scaler_y.inverse_transform(model.predict(X_val_s, verbose=0)).ravel()
y_pred_train = scaler_y.inverse_transform(model.predict(X_train_s, verbose=0)).ravel()
mse = mean_squared_error(y_val, y_pred_val)
rmse = np.sqrt(mse)
mae = mean_absolute_error(y_val, y_pred_val)
r2 = r2_score(y_val, y_pred_val)
r2_train = r2_score(y_train, y_pred_train)
print('\n验证集指标: MSE=%.4f  RMSE=%.4f  MAE=%.4f  R2=%.4f' % (mse, rmse, mae, r2))
print('训练集 R2=%.4f' % r2_train)

# ---------- 可视化 ----------
# 1) 损失曲线
plt.figure(figsize=(7, 4.5))
plt.plot(history.history['loss'], label='train loss')
plt.plot(history.history['val_loss'], label='val loss')
plt.xlabel('epoch'); plt.ylabel('MSE (standardized)')
plt.title('Training / validation loss')
plt.legend(); plt.grid(alpha=0.3)
plt.tight_layout(); plt.savefig('output/multivariate_loss.png', dpi=150)
plt.close('all')

# 2) 残差图
residuals = y_val.ravel() - y_pred_val
plt.figure(figsize=(7, 4.5))
plt.scatter(y_pred_val, residuals, c='steelblue', s=25)
plt.axhline(0, color='red', lw=1.5, linestyle='--')
plt.xlabel('predicted MEDV'); plt.ylabel('residual')
plt.title('Residual plot (validation set)')
plt.grid(alpha=0.3)
plt.tight_layout(); plt.savefig('output/multivariate_residual.png', dpi=150)
plt.close('all')

# 3) 特征重要性（标准化后权重的绝对值）
weights = model.layers[0].get_weights()[0].ravel()
order = np.argsort(-np.abs(weights))
plt.figure(figsize=(7.5, 4.5))
colors = ['steelblue' if weights[i] >= 0 else 'indianred' for i in order]
plt.bar([feature_names[i] for i in order], np.abs(weights)[order], color=colors)
plt.ylabel('|weight| (standardized features)')
plt.title('Feature importance (blue: positive, red: negative)')
plt.xticks(rotation=45)
plt.tight_layout(); plt.savefig('output/multivariate_importance.png', dpi=150)
plt.close('all')

print('已保存图片: multivariate_loss.png / multivariate_residual.png / multivariate_importance.png')
print('\n标准化后的权重(按重要性排序):')
for i in order:
    print('  %-8s w = %+.4f' % (feature_names[i], weights[i]))
