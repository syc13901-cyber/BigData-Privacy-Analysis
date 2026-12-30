# -*- coding: utf-8 -*-
# 实验2：MNIST 卷积神经网络（MNIST 原始 idx 数据版本）
# 修改说明：
# 1.【修改】原代码通过 from tensorflow.examples.tutorials.mnist import input_data
#   读取数据，该模块在 TF 2.x 中已移除；改为用标准库 gzip + struct 自行解析
#   MNISTdata/ 下的 4 个 idx 文件（数据格式与模块读取完全一致）。
# 2.【修改】原代码使用 TF 1.x 接口（tf.placeholder / tf.Session /
#   tf.initialize_all_variables），改用 tensorflow.compat.v1 兼容运行；
#   initialize_all_variables 更名为 global_variables_initializer。
# 3.【新增】固定随机种子；记录训练过程的损失/准确率并绘图；
#   最终在完整 10000 张测试集上评估（原代码只取前 256 张）。
import os
import gzip
import struct
import numpy as np
import tensorflow.compat.v1 as tf
tf.disable_v2_behavior()

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

np.random.seed(42)
tf.set_random_seed(42)


# 【新增】自行实现 MNIST idx 数据读取（替代已移除的 tensorflow.examples 模块）
def read_idx_images(path):
    with gzip.open(path, 'rb') as f:
        magic, num, rows, cols = struct.unpack('>IIII', f.read(16))
        data = np.frombuffer(f.read(), dtype=np.uint8).reshape(num, rows * cols)
    return data.astype(np.float32) / 255.0

def read_idx_labels(path, num_classes=10):
    with gzip.open(path, 'rb') as f:
        magic, num = struct.unpack('>II', f.read(8))
        labels = np.frombuffer(f.read(), dtype=np.uint8)
    one_hot = np.zeros((num, num_classes), dtype=np.float32)
    one_hot[np.arange(num), labels] = 1.0
    return one_hot, labels

class _Split(object):
    def __init__(self, images, labels, labels_raw):
        self.images, self.labels, self.labels_raw = images, labels, labels_raw

class MNISTData(object):
    def __init__(self, folder):
        self.train = _Split(
            read_idx_images(os.path.join(folder, 'train-images-idx3-ubyte.gz')),
            *self._labels(os.path.join(folder, 'train-labels-idx1-ubyte.gz')))
        self.test = _Split(
            read_idx_images(os.path.join(folder, 't10k-images-idx3-ubyte.gz')),
            *self._labels(os.path.join(folder, 't10k-labels-idx1-ubyte.gz')))

    @staticmethod
    def _labels(path):
        onehot, raw = read_idx_labels(path)
        return onehot, raw

mnist = MNISTData("MNISTdata/")
print('训练集:', mnist.train.images.shape, '测试集:', mnist.test.images.shape)

#Parameters
learning_rate = 0.001
training_iters = 100000
batch_size = 128
display_step = 10
#Network Parameters
n_input = 784#MNIST data input(image shape = [28,28])
n_classes = 10#MNIST total classes (0-9digits)
dropout = 0.75# probability to keep units


#tf Graph input
x = tf.placeholder(tf.float32, [None, n_input])
y = tf.placeholder(tf.float32, [None, n_classes])
keep_prob = tf.placeholder(tf.float32)#drop(keep probability)

#Create model
def conv2d(image, w, b):
    return tf.nn.relu(tf.nn.bias_add(tf.nn.conv2d(image, w, strides=[1, 1, 1, 1], padding='SAME'), b))

def max_pooling(image, k):
    return tf.nn.max_pool(image, ksize=[1, k, k, 1], strides=[1, k, k, 1], padding='SAME')

# 【修正】原代码用 tf.random_normal（默认标准差 1）初始化权重，初始输出巨大，
# 交叉熵损失高达数百，收敛慢且不稳定；改为截断正态(stddev=0.1)初始化权重、
# 常数 0.1 初始化偏置。
weights = {
    'wc1': tf.Variable(tf.truncated_normal([5, 5, 1, 32], stddev=0.1)),
    'wc2': tf.Variable(tf.truncated_normal([5, 5, 32, 64], stddev=0.1)),
    'wd1': tf.Variable(tf.truncated_normal([7 * 7 * 64, 1024], stddev=0.1)),
    'out': tf.Variable(tf.truncated_normal([1024, n_classes], stddev=0.1))
}
biases = {
    'bc1': tf.Variable(tf.constant(0.1, shape=[32])),
    'bc2': tf.Variable(tf.constant(0.1, shape=[64])),
    'bd1': tf.Variable(tf.constant(0.1, shape=[1024])),
    'out': tf.Variable(tf.constant(0.1, shape=[n_classes]))
}

def conv_net(_X, _weights, _biases, _dropout):
    #Layer 1
    _X = tf.reshape(_X, [-1, 28, 28, 1])
    conv1 = conv2d(_X, _weights['wc1'], _biases['bc1'])
    conv1 = max_pooling(conv1, k=2)
    conv1 = tf.nn.dropout(conv1, keep_prob=_dropout)
    #Layer 2
    conv2 = conv2d(conv1, _weights['wc2'], _biases['bc2'])
    conv2 = max_pooling(conv2, k=2)
    conv2 = tf.nn.dropout(conv2, keep_prob=_dropout)
    #Fully Connected
    dense1 = tf.reshape(conv2, [-1, _weights['wd1'].get_shape().as_list()[0]])
    dense1 = tf.nn.relu(tf.add(tf.matmul(dense1, _weights['wd1']), _biases['bd1']))
    dense1 = tf.nn.dropout(dense1, _dropout)
    out = tf.add(tf.matmul(dense1, _weights['out']), _biases['out'])
    return out

#Construct model
pred = conv_net(x, weights, biases, keep_prob)
cost = tf.reduce_mean(tf.nn.softmax_cross_entropy_with_logits(labels=y, logits=pred))
optimizer = tf.train.AdamOptimizer(learning_rate=learning_rate).minimize(cost)

#Evaluate model
correct_pred = tf.equal(tf.argmax(pred, 1), tf.argmax(y, 1))
accuracy = tf.reduce_mean(tf.cast(correct_pred, tf.float32))
init = tf.global_variables_initializer()      # 【修改】initialize_all_variables 已弃用

os.makedirs('output', exist_ok=True)
step_hist, loss_hist, acc_hist = [], [], []
train_labels_raw = mnist.train.labels_raw

with tf.Session() as sess:
    sess.run(init)
    step = 1
    while step * batch_size < training_iters:
        idx = np.random.randint(0, len(mnist.train.images), batch_size)   # 【修改】自实现 next_batch
        batch_xs, batch_ys = mnist.train.images[idx], mnist.train.labels[idx]
        sess.run(optimizer, feed_dict={x: batch_xs, y: batch_ys, keep_prob: dropout})
        if step % display_step == 0:
            acc = sess.run(accuracy, feed_dict={x: batch_xs, y: batch_ys, keep_prob: 1.})
            loss = sess.run(cost, feed_dict={x: batch_xs, y: batch_ys, keep_prob: 1.})
            step_hist.append(step * batch_size)
            loss_hist.append(loss)
            acc_hist.append(acc)
            print("Iter " + str(step * batch_size) + ", Minibatch Loss= " + "{:.6f}".format(loss) +
                  ", Training Accuracy= " + "{:.5f}".format(acc))

        step += 1
    print("Optimization Finished!")

    # 【修改】原代码只在 256 张测试图上评估，这里在完整测试集上评估
    test_acc_256 = sess.run(accuracy, feed_dict={x: mnist.test.images[:256],
                                                 y: mnist.test.labels[:256], keep_prob: 1.})
    print("Testing Accuracy (前256张): {:.5f}".format(test_acc_256))
    full_acc = sess.run(accuracy, feed_dict={x: mnist.test.images,
                                             y: mnist.test.labels, keep_prob: 1.})
    print("Testing Accuracy (完整10000张): {:.5f}".format(full_acc))

    # 【新增】保存预测示例
    sample_pred = sess.run(tf.argmax(pred, 1), feed_dict={x: mnist.test.images[:16], keep_prob: 1.})
    fig, axes = plt.subplots(2, 8, figsize=(14, 4))
    for k in range(16):
        ax = axes[k // 8][k % 8]
        ax.imshow(mnist.test.images[k].reshape(28, 28), cmap='gray')
        ax.set_title('pred %d / true %d' % (sample_pred[k], mnist.test.labels_raw[k]), fontsize=9)
        ax.axis('off')
    plt.tight_layout()
    plt.savefig('output/mnist_idx_predictions.png', dpi=150)
    plt.close('all')

# 【新增】训练曲线
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
ax1.plot(step_hist, loss_hist, lw=1.2)
ax1.set_xlabel('training samples seen'); ax1.set_ylabel('minibatch loss')
ax1.set_title('Loss during training'); ax1.grid(alpha=0.3)
ax2.plot(step_hist, acc_hist, lw=1.2, color='orange')
ax2.set_xlabel('training samples seen'); ax2.set_ylabel('minibatch accuracy')
ax2.set_title('Accuracy during training'); ax2.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('output/mnist_idx_curves.png', dpi=150)
print('图片已保存: output/mnist_idx_curves.png, output/mnist_idx_predictions.png')
