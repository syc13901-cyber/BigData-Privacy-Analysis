# -*- coding: utf-8 -*-
# 实验3：LSTM 拟合正弦波（序列回归）
# 修改说明：
# 1.【修改】原代码依赖 tf.contrib.rnn / tf.contrib.layers / tf.contrib.learn 与
#   SKCompat（contrib 在 TF 2.x 中已彻底移除，Estimator 接口也已废弃）。
#   本版本用 tf.keras 重建等价结构：
#   两层 LSTM(HIDDEN_SIZE=30) 堆叠 -> 全连接线性层(1)，损失 MSE，
#   优化器 Adagrad(lr=0.1)，训练总步数约 3000（10 epoch × 970 样本/32 ≈ 303 步）。
# 2.【修改】plt.show() 改为保存图片；训练后计算 RMSE 并绘制预测曲线。
# 3.【新增】固定随机种子，输出训练损失曲线。
import os
import numpy as np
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

# 神经网络参数
HIDDEN_SIZE = 30    # LSTM隐藏节点个数
NUM_LAYERS = 2      # LSTM层数
TIMESTEPS = 10      # 循环神经网络截断长度
BATCH_SIZE = 32     # batch大小

# 数据参数
TRAINING_STEPS = 3000    # 训练轮数（总梯度更新步数）
TRAINING_EXAMPLES = 10000  # 训练数据个数
TESTING_EXAMPLES = 1000    # 测试数据个数
SAMPLE_GAP = 0.01          # 采样间隔


def generate_data(seq):
    # 序列的第i项和后面的TIMESTEPS-1项合在一起作为输入，第i+TIMESTEPS项作为输出
    X = []
    y = []
    for i in range(len(seq) - TIMESTEPS - 1):
        # 【修正】原代码 X.append([seq[i:i+TIMESTEPS]]) 会产生形状 (N,1,TIMESTEPS)
        # 即只有 1 个时间步、每步 10 维输入，与注释"前 TIMESTEPS 项作为输入"的
        # 时间序列语义不符；修正为 (N, TIMESTEPS, 1)
        X.append(seq[i:i + TIMESTEPS].reshape(TIMESTEPS, 1))
        y.append([seq[i + TIMESTEPS]])
    return np.array(X, dtype=np.float32), np.array(y, dtype=np.float32)


# 用sin生成训练和测试数据集
test_start = TRAINING_EXAMPLES * SAMPLE_GAP
test_end = (TRAINING_EXAMPLES + TESTING_EXAMPLES) * SAMPLE_GAP
train_X, train_y = generate_data(
    np.sin(np.linspace(0, test_start, TRAINING_EXAMPLES, dtype=np.float32)))
test_X, test_y = generate_data(
    np.sin(np.linspace(test_start, test_end, TESTING_EXAMPLES, dtype=np.float32)))
print('训练集:', train_X.shape, train_y.shape)
print('测试集:', test_X.shape, test_y.shape)

# 建立深层循环网络模型（tf.keras 等价实现）
model = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(TIMESTEPS, 1)),
    tf.keras.layers.LSTM(HIDDEN_SIZE, return_sequences=True),
    tf.keras.layers.LSTM(HIDDEN_SIZE),
    tf.keras.layers.Dense(1),          # 无激活函数 = 线性回归层
])
model.compile(loss='mse', optimizer=tf.keras.optimizers.Adagrad(learning_rate=0.1))
model.summary()

# 约 3000 步：9700/32 ≈ 303 步/epoch × 10 epoch
steps_per_epoch = len(train_X) // BATCH_SIZE
epochs = max(1, int(round(TRAINING_STEPS / steps_per_epoch)))
print('steps_per_epoch = %d, epochs = %d, 总步数 ≈ %d'
      % (steps_per_epoch, epochs, steps_per_epoch * epochs))

history = model.fit(train_X, train_y, batch_size=BATCH_SIZE,
                    epochs=epochs, verbose=2)

# 使用训练好的模型对测试集进行预测
predicted = model.predict(test_X, verbose=0)

# 计算 rmse 作为评价指标
rmse = np.sqrt(((predicted - test_y) ** 2).mean())
print('Mean Square Error is: %f' % rmse)

# 对预测曲线绘图
fig = plt.figure(figsize=(12, 4))
plot_predicted = plt.plot(predicted, label='predicted')
plot_test = plt.plot(test_y, label='real_sin')
plt.legend([plot_predicted[0], plot_test[0]], ['predicted', 'real_sin'])
plt.title('LSTM prediction on sin wave (RMSE = %.4f)' % rmse)
plt.xlabel('time step')
plt.tight_layout()
plt.savefig('output/sin_prediction.png', dpi=150)
plt.close('all')

# 训练损失曲线
plt.figure(figsize=(7, 4))
plt.plot(history.history['loss'], lw=1.2)
plt.xlabel('epoch'); plt.ylabel('MSE')
plt.title('Training loss')
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('output/sin_loss.png', dpi=150)
plt.close('all')
print('图片已保存: output/sin_prediction.png, output/sin_loss.png')
