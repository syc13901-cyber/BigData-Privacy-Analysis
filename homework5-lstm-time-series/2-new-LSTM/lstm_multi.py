# -*- coding: utf-8 -*-
# 实验2：双变量输出 LSTM 时间序列预测（多输入 6 维 -> 多输出 2 维）
# 原代码情况与修改说明：
# 1.【数据】原代码读取 os.getcwd()+'\\data\\dataset_2.csv'（8 列：6 个输入特征 +
#   2 个输出特征），但压缩包中并不包含该文件。本实验用 elec_load.csv 构造等价数据：
#   每行为 [Load(t-5)...Load(t), Load(t+1), Load(t+2)]，共 8 列，
#   前 6 列作输入、后 2 列作输出，保留原网络的多维输入/多维输出结构。
# 2.【修改】原代码基于 TensorFlow 1.x 的 tf.nn.rnn_cell.BasicLSTMCell +
#   dynamic_rnn 图模式接口；本机 TensorFlow 2.21（Keras 3）中该接口已不可用
#   （`BasicLSTMCell is not available with Keras 3`），改用 tf.keras 重建等价结构：
#   输入(15,6) -> LSTM(20, return_sequences=True) -> LSTM(20, return_sequences=True)
#   -> Dense(2)，即"2 层各 20 单元 LSTM + 每时间步线性输出 2 维"，与原网络一致。
# 3.【修正】原代码测试集标准化使用测试集自身均值/方差（数据泄漏），改为统一使用
#   训练段落统计量；get_train_data 的 time_step 默认值(15)与常量(20)不一致，统一为 15。
# 4.【修改】模型保存路径 \\data\\module 改为 ./output/model；预测结果保存图片并
#   输出 MAPE 指标。
import os
import numpy as np
import pandas as pd
import tensorflow as tf

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

np.random.seed(42)
tf.random.set_seed(42)
os.makedirs('output/model', exist_ok=True)

# 读取数据并构造 8 列矩阵
raw = pd.read_csv('elec_load.csv').values.ravel().astype(np.float64)
rows = []
for i in range(len(raw) - 7):
    rows.append(list(raw[i:i + 8]))          # 6 个历史值 + 2 个未来值
data = np.array(rows)
print('构造数据集:', data.shape)

# 定义设置LSTM常量
rnn_unit = 20        # 隐层单元的数量
input_size = 6       # 输入矩阵维度
output_size = 2      # 输出矩阵维度
lr = 0.0006          # 学习率
time_step = 15       # 设置时间步长

train_begin, train_end = 0, 10000
test_begin = 10000

# 用训练段落统计量做标准化（【修正】避免测试集信息泄漏）
seg_mean = data[train_begin:train_end].mean(axis=0)
seg_std = data[train_begin:train_end].std(axis=0)
data_norm = (data - seg_mean) / seg_std


# 制作带时间步长的训练集
def get_train_data(batch_size=60, time_step=15, train_begin=0, train_end=5800):
    batch_index = []
    data_train = data_norm[train_begin:train_end]
    train_x, train_y = [], []
    for i in range(len(data_train) - time_step):
        if i % batch_size == 0:
            batch_index.append(i)
        x = data_train[i:i + time_step, :6]
        y = data_train[i:i + time_step, 6:]
        train_x.append(x.tolist())
        train_y.append(y.tolist())
    batch_index.append((len(data_train) - time_step))
    return batch_index, np.array(train_x, dtype=np.float32), np.array(train_y, dtype=np.float32)


# 制作带时间步长的测试集（不重叠切分，与原文一致）
def get_test_data(time_step=15, test_begin=5800):
    data_test = data_norm[test_begin:]
    size = (len(data_test) + time_step - 1) // time_step
    test_x, test_y = [], []
    for i in range(size - 1):
        x = data_test[i * time_step:(i + 1) * time_step, :6]
        y = data_test[i * time_step:(i + 1) * time_step, 6:]
        test_x.append(x.tolist())
        test_y.extend(y.tolist())
    test_x.append((data_test[(size - 1) * time_step:, :6]).tolist())
    test_y.extend((data_test[(size - 1) * time_step:, 6:]).tolist())
    return test_x, test_y


# —————— 定义 LSTM 网络（tf.keras 等价实现） ——————
model = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(time_step, input_size)),
    tf.keras.layers.LSTM(rnn_unit, return_sequences=True),   # cell1
    tf.keras.layers.LSTM(rnn_unit, return_sequences=True),   # cell2
    tf.keras.layers.Dense(output_size),                      # 每时间步线性输出 2 维
])
model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=lr), loss='mse')
model.summary()

# —————— LSTM模型训练 ——————
def train_lstm(batch_size=60, time_step=15, train_begin=0, train_end=10000):
    batch_index, train_x, train_y = get_train_data(batch_size, time_step, train_begin, train_end)
    print('训练样本序列数:', len(train_x))
    # 与原代码相同：11 个 epoch，每个 epoch 以 60 个序列为一批遍历全部训练序列
    history = model.fit(train_x, train_y, batch_size=batch_size,
                        epochs=11, verbose=2)
    model.save_weights('./output/model/lstm2.weights.h5')
    print('保存模型权重：./output/model/lstm2.weights.h5')
    return history.history['loss']


# —————— LSTM模型预测 ——————
def prediction(time_step=15):
    test_x, test_y = get_test_data(time_step)
    # 【修正】最后一个窗口长度不足 time_step，不能整体 np.array 成矩形张量；
    # 前 len(test_x)-1 个窗口均为完整的 (15,6)，一次性批量预测（与原逐窗口结果一致）
    x_all = np.array(test_x[:-1], dtype=np.float32)
    prob_all = model.predict(x_all, verbose=0)      # (N, 15, 2)
    test_predict = []
    for step in range(prob_all.shape[0]):
        predict = prob_all[step].reshape(-1, 1)
        test_predict.extend(predict)

    # 循环输出其中一个预测变量（第一个输出通道）
    predict_test = []
    for i in range(len(test_predict)):
        if i % 2 == 0:
            predict_test.append(test_predict[i])
    # 循环输出测试原始数据
    y_test = []
    test_y = np.array(test_y).reshape(-1, 1)
    for i in range(len(test_y)):
        if i % 2 == 0:
            y_test.append(test_y[i])
    # 数据反归一化（用训练集统计量）
    test_y = np.array(y_test) * seg_std[6] + seg_mean[6]
    test_predict = np.array(predict_test) * seg_std[6] + seg_mean[6]
    # 【修正】负荷数据中存在真实值为 0 的采样点，直接计算 MAPE 会除零爆炸；
    # 仅在 |真实值|>1 的样本上统计相对误差
    truth = test_y[:len(test_predict)]
    mask = np.abs(truth) > 1.0
    acc = np.average(np.abs(test_predict[mask] - truth[mask]) / np.abs(truth[mask]))
    print('预测平均相对误差 MAPE = %.2f%%' % (acc * 100))
    print('预测值样例: pred = %.2f, true = %.2f' % (test_predict.ravel()[0], test_y.ravel()[0]))

    # 以双面板图表示结果：左为前 800 个时间点（约 53 个预测窗口）的放大对比，
    # 右为预测-真实散点（论文中常用，可直观看出偏差分布）
    n_show = min(800, len(test_predict))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.2))
    ax1.plot(list(range(n_show)), test_predict[:n_show], color='b', label='predicted', lw=1.2)
    ax1.plot(list(range(n_show)), test_y[:n_show], color='r', label='actual', lw=1.0, alpha=0.75)
    ax1.set_xlabel('time step (15 min)')
    ax1.set_ylabel('load')
    ax1.set_title('Prediction vs actual (first %d points)' % n_show)
    ax1.legend()
    ax2.scatter(test_y[:len(test_predict)], test_predict, s=2, alpha=0.25, c='steelblue')
    lim = [min(test_y.min(), test_predict.min()), max(test_y.max(), test_predict.max())]
    ax2.plot(lim, lim, 'r--', lw=1.2, label='y = x')
    ax2.set_xlabel('actual load')
    ax2.set_ylabel('predicted load')
    ax2.set_title('Predicted vs actual (MAPE = %.2f%%)' % (acc * 100))
    ax2.legend()
    plt.tight_layout()
    plt.savefig('output/lstm_multi_prediction.png', dpi=150)
    plt.close('all')
    return acc


if __name__ == '__main__':
    loss_hist = train_lstm()
    # 训练损失曲线
    plt.figure(figsize=(7, 4))
    plt.plot(range(len(loss_hist)), loss_hist, 'o-')
    plt.xlabel('epoch'); plt.ylabel('MSE (normalized)')
    plt.title('Training loss')
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig('output/lstm_multi_loss.png', dpi=150)
    plt.close('all')
    prediction()
    print('图片已保存: output/lstm_multi_loss.png, output/lstm_multi_prediction.png')
