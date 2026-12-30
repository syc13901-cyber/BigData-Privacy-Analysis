# -*- coding: utf-8 -*-
# 实验1：LSTM 电力负荷时间序列预测（单变量多步单值预测）
# 修改说明：
# 1.【修改】原代码 import tensorflow.contrib.learn（TF 2.x 已移除），且混用旧版
#   Keras 1.x 接口（input_dim/output_dim、nb_epoch）。本版本统一改用
#   TensorFlow 2.x 内置的 tf.keras 接口，模型结构保持不变：
#   LSTM(50, return_sequences=True) -> Dropout(0.2) -> LSTM(200) -> Dropout(0.2)
#   -> Dense(1) -> linear。
# 2.【修正】pandas.read_csv 的 error_bad_lines 参数在新版 pandas 中已移除；
#   本数据文件无坏行，直接按默认参数读取。
# 3.【修改】plt.show() 改为保存图片（Agg 后端），训练完成后计算 RMSE/MAE/MAPE。
# 4.【新增】保存训练损失曲线、预测对比图；固定随机种子保证可复现。
import os
import numpy as np
import pandas as pd
import tensorflow as tf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
np.random.seed(42)
tf.random.set_seed(42)
os.makedirs('output', exist_ok=True)

# 我们先取了前 1500 个样本，先观察一下数据
data = pd.read_csv('./elec_load.csv')          # 【修正】error_bad_lines 参数已移除
plt.figure(figsize=(10, 3.5))
plot_test, = plt.plot(data.values[:1500], label='Load')
plt.legend(handles=[plot_test])
plt.title('Electricity load (first 1500 samples)')
plt.tight_layout()
plt.savefig('output/load_raw.png', dpi=150)
plt.close('all')
# 从图中可以大致看出，每 100 个采样呈现一个循环，这跟我们每天 96 个采样点吻合。

# 数据预处理：每个数据减去均值，并按照最大值进行缩放
print(data.describe())

plt.figure(figsize=(10, 3.5))
array = (data.values - 147.0) / 339.0
plot_test, = plt.plot(array[:1500], label='Normalized Load')
plt.legend(handles=[plot_test])
plt.title('Normalized load (first 1500 samples)')
plt.tight_layout()
plt.savefig('output/load_normalized.png', dpi=150)
plt.close('all')

# 构建数据集 (本例中，通过最近的 5 个值预测下一个值)
listX = []
listy = []
X = {}
y = {}

for i in range(0, len(array) - 6):
    listX.append(array[i:i+5].reshape([5, 1]))
    listy.append(array[i+6])

arrayX = np.array(listX)    #  (140250, 5, 1)
arrayy = np.array(listy)    #  (140250, 1)

# 划分数据集
X['train'] = arrayX[0:13000]
X['test'] = arrayX[13000:14000]

y['train'] = arrayy[0:13000]
y['test'] = arrayy[13000:14000]

# 建立模型：两层 LSTM，每层输出后接 Dropout，最后线性回归输出
model = tf.keras.Sequential([
    tf.keras.layers.LSTM(50, input_shape=(5, 1), return_sequences=True),
    tf.keras.layers.Dropout(0.2),
    tf.keras.layers.LSTM(200, return_sequences=False),   # 【修改】旧版 input_dim=100 为无效参数
    tf.keras.layers.Dropout(0.2),
    tf.keras.layers.Dense(1),
    tf.keras.layers.Activation('linear'),
])

model.compile(loss='mse', optimizer='rmsprop')       # 【修改】与原文一致
model.summary()

# Fit the model to the data
history = model.fit(X['train'], y['train'], batch_size=512,
                    epochs=10, validation_split=0.08, verbose=2)  # 【修改】nb_epoch → epochs
test_results = model.predict(X['test'])

# Rescale the test dataset and predicted data
test_results = test_results * 339 + 147
y_test_true = y['test'] * 339 + 147

# 【新增】量化评估
rmse = np.sqrt(np.mean((test_results - y_test_true) ** 2))
mae = np.mean(np.abs(test_results - y_test_true))
mape = np.mean(np.abs((test_results - y_test_true) / (y_test_true + 1e-8))) * 100
print('测试集 RMSE = %.4f, MAE = %.4f, MAPE = %.2f%%' % (rmse, mae, mape))

# 预测值与真实值对比图
plt.figure(figsize=(12, 4))
plot_predicted, = plt.plot(test_results, label='predicted', lw=1.0)
plot_test, = plt.plot(y_test_true, label='test', lw=1.0)
plt.legend(handles=[plot_predicted, plot_test])
plt.title('LSTM prediction vs actual (test set, %d points)' % len(y_test_true))
plt.xlabel('time step (15 min)')
plt.ylabel('load')
plt.tight_layout()
plt.savefig('output/load_prediction.png', dpi=150)
plt.close('all')

# 【新增】训练损失曲线
plt.figure(figsize=(7, 4))
plt.plot(history.history['loss'], 'o-', label='train loss')
plt.plot(history.history['val_loss'], 's-', label='val loss')
plt.xlabel('epoch'); plt.ylabel('MSE (normalized)')
plt.title('Training / validation loss')
plt.legend(); plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('output/load_loss.png', dpi=150)
print('图片已保存: output/load_raw.png, load_normalized.png, load_prediction.png, load_loss.png')
