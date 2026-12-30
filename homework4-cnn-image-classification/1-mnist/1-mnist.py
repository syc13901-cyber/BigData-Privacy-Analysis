# -*- coding: utf-8 -*-
# 实验1：基于 CNN 的 MNIST 手写数字识别（PNG 图片数据集版本）
# 修改说明：
# 1.【修改】原代码使用 TensorFlow 1.x 图模式接口（tf.placeholder / tf.Session /
#   tf.get_variable 等），在 TF 2.x 中通过 tensorflow.compat.v1 + disable_v2_behavior()
#   兼容运行。
# 2.【修改】tf.contrib.layers.l2_regularizer 在 TF 2.x 中已随 contrib 模块移除，
#   改为手写等价的 L2 正则函数（0.001 * tf.nn.l2_loss(w)）。
# 3.【修正】read_image 中按 os.listdir 的返回顺序给类别编号，顺序不保证稳定；
#   改为 sorted() 排序后编号，保证训练集/测试集标签一致。
# 4.【修改】plt.show() 在脚本环境无法弹窗，改为保存图片（matplotlib Agg 后端）。
# 5.【新增】固定随机种子；记录每轮训练/测试的损失与准确率并绘制曲线；
#   训练结束后保存 12 张测试样本的预测结果图，并输出最终测试准确率。
import os
import glob
import numpy as np
from skimage import io, transform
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

#将所有的图片重新设置尺寸为32*32
w = 32
h = 32
c = 1

#mnist数据集中训练数据和测试数据保存地址
train_path = "mnist/train/"
test_path = "mnist/test/"

#读取图片及其标签函数
def read_image(path):
    label_dir = [path + x for x in sorted(os.listdir(path)) if os.path.isdir(path + x)]  # 【修正】sorted 保证类别编号稳定
    images = []
    labels = []
    for index, folder in enumerate(label_dir):
        for img in glob.glob(folder + '/*.png'):
            image = io.imread(img)
            image = transform.resize(image, (w, h, c))
            images.append(image)
            labels.append(index)
    return np.asarray(images, dtype=np.float32), np.asarray(labels, dtype=np.int32)

print('正在读取训练图片 ...')
train_data, train_label = read_image(train_path)
print('正在读取测试图片 ...')
test_data, test_label = read_image(test_path)
print('训练集:', train_data.shape, '测试集:', test_data.shape)

#打乱训练数据及测试数据
train_image_num = len(train_data)
train_image_index = np.arange(train_image_num)
np.random.shuffle(train_image_index)
train_data = train_data[train_image_index]
train_label = train_label[train_image_index]

test_image_num = len(test_data)
test_image_index = np.arange(test_image_num)
np.random.shuffle(test_image_index)
test_data = test_data[test_image_index]
test_label = test_label[test_image_index]

#搭建CNN
x = tf.placeholder(tf.float32, [None, w, h, c], name='x')
y_ = tf.placeholder(tf.int32, [None], name='y_')

def inference(input_tensor, train, regularizer):
    #第一层：卷积层，过滤器的尺寸为5×5，深度为6,不使用全0补充，步长为1。
    #尺寸变化：32×32×1->28×28×6
    with tf.variable_scope('layer1-conv1'):
        conv1_weights = tf.get_variable('weight', [5, 5, c, 6], initializer=tf.truncated_normal_initializer(stddev=0.1))
        conv1_biases = tf.get_variable('bias', [6], initializer=tf.constant_initializer(0.0))
        conv1 = tf.nn.conv2d(input_tensor, conv1_weights, strides=[1, 1, 1, 1], padding='VALID')
        relu1 = tf.nn.relu(tf.nn.bias_add(conv1, conv1_biases))

    #第二层：池化层，过滤器的尺寸为2×2，使用全0补充，步长为2。
    #尺寸变化：28×28×6->14×14×6
    with tf.name_scope('layer2-pool1'):
        pool1 = tf.nn.max_pool(relu1, ksize=[1, 2, 2, 1], strides=[1, 2, 2, 1], padding='SAME')

    #第三层：卷积层，过滤器的尺寸为5×5，深度为16,不使用全0补充，步长为1。
    #尺寸变化：14×14×6->10×10×16
    with tf.variable_scope('layer3-conv2'):
        conv2_weights = tf.get_variable('weight', [5, 5, 6, 16], initializer=tf.truncated_normal_initializer(stddev=0.1))
        conv2_biases = tf.get_variable('bias', [16], initializer=tf.constant_initializer(0.0))
        conv2 = tf.nn.conv2d(pool1, conv2_weights, strides=[1, 1, 1, 1], padding='VALID')
        relu2 = tf.nn.relu(tf.nn.bias_add(conv2, conv2_biases))

    #第四层：池化层，过滤器的尺寸为2×2，使用全0补充，步长为2。
    #尺寸变化：10×10×16->5×5×16
    with tf.variable_scope('layer4-pool2'):
        pool2 = tf.nn.max_pool(relu2, ksize=[1, 2, 2, 1], strides=[1, 2, 2, 1], padding='SAME')

    #将第四层池化层的输出转化为第五层全连接层的输入格式：5×5×16 的矩阵拉直成 400 维向量
    pool_shape = pool2.get_shape().as_list()
    nodes = pool_shape[1] * pool_shape[2] * pool_shape[3]
    reshaped = tf.reshape(pool2, [-1, nodes])

    #第五层：全连接层，nodes=5×5×16=400，400->120
    with tf.variable_scope('layer5-fc1'):
        fc1_weights = tf.get_variable('weight', [nodes, 120], initializer=tf.truncated_normal_initializer(stddev=0.1))
        if regularizer != None:
            tf.add_to_collection('losses', regularizer(fc1_weights))
        fc1_biases = tf.get_variable('bias', [120], initializer=tf.constant_initializer(0.1))
        fc1 = tf.nn.relu(tf.matmul(reshaped, fc1_weights) + fc1_biases)
        if train:
            fc1 = tf.nn.dropout(fc1, 0.5)

    #第六层：全连接层，120->84
    with tf.variable_scope('layer6-fc2'):
        fc2_weights = tf.get_variable('weight', [120, 84], initializer=tf.truncated_normal_initializer(stddev=0.1))
        if regularizer != None:
            tf.add_to_collection('losses', regularizer(fc2_weights))
        fc2_biases = tf.get_variable('bias', [84], initializer=tf.truncated_normal_initializer(stddev=0.1))
        fc2 = tf.nn.relu(tf.matmul(fc1, fc2_weights) + fc2_biases)
        if train:
            fc2 = tf.nn.dropout(fc2, 0.5)

    #第七层：全连接层（近似表示），84->10
    with tf.variable_scope('layer7-fc3'):
        fc3_weights = tf.get_variable('weight', [84, 10], initializer=tf.truncated_normal_initializer(stddev=0.1))
        if regularizer != None:
            tf.add_to_collection('losses', regularizer(fc3_weights))
        fc3_biases = tf.get_variable('bias', [10], initializer=tf.truncated_normal_initializer(stddev=0.1))
        logit = tf.matmul(fc2, fc3_weights) + fc3_biases
    return logit

# 【修改】tf.contrib.layers.l2_regularizer 已移除，手写等价 L2 正则项
def l2_regularizer(scale):
    def regularizer(weights):
        return scale * tf.nn.l2_loss(weights)
    return regularizer

regularizer = l2_regularizer(0.001)
y = inference(x, False, regularizer)
cross_entropy = tf.nn.sparse_softmax_cross_entropy_with_logits(logits=y, labels=y_)
cross_entropy_mean = tf.reduce_mean(cross_entropy)
loss = cross_entropy_mean + tf.add_n(tf.get_collection('losses'))
train_op = tf.train.AdamOptimizer(0.001).minimize(loss)
correct_prediction = tf.equal(tf.cast(tf.argmax(y, 1), tf.int32), y_)
accuracy = tf.reduce_mean(tf.cast(correct_prediction, tf.float32))

#每次获取batch_size个样本进行训练或测试
def get_batch(data, label, batch_size):
    for start_index in range(0, len(data) - batch_size + 1, batch_size):
        slice_index = slice(start_index, start_index + batch_size)
        yield data[slice_index], label[slice_index]

os.makedirs('output', exist_ok=True)
train_loss_hist, train_acc_hist = [], []
test_loss_hist, test_acc_hist = [], []

#创建Session会话
with tf.Session() as sess:
    #初始化所有变量(权值，偏置等)
    sess.run(tf.global_variables_initializer())

    #将所有样本训练10次，每次训练中以64个为一组训练完所有样本。
    train_num = 10
    batch_size = 64

    for i in range(train_num):
        train_loss, train_acc, batch_num = 0, 0, 0
        for train_data_batch, train_label_batch in get_batch(train_data, train_label, batch_size):
            _, err, acc = sess.run([train_op, loss, accuracy], feed_dict={x: train_data_batch, y_: train_label_batch})
            train_loss += err
            train_acc += acc
            batch_num += 1
        train_loss /= batch_num
        train_acc /= batch_num
        print("epoch %2d  train loss: %.4f  train acc: %.4f" % (i + 1, train_loss, train_acc))

        test_loss, test_acc, batch_num = 0, 0, 0
        for test_data_batch, test_label_batch in get_batch(test_data, test_label, batch_size):
            err, acc = sess.run([loss, accuracy], feed_dict={x: test_data_batch, y_: test_label_batch})
            test_loss += err
            test_acc += acc
            batch_num += 1
        test_loss /= batch_num
        test_acc /= batch_num
        print("        test  loss: %.4f  test  acc: %.4f" % (test_loss, test_acc))
        train_loss_hist.append(train_loss); train_acc_hist.append(train_acc)
        test_loss_hist.append(test_loss);   test_acc_hist.append(test_acc)

    # 最终全量测试集准确率
    final_acc = sess.run(accuracy, feed_dict={x: test_data, y_: test_label})
    print('最终测试集准确率: %.4f' % final_acc)

    # 保存 12 张测试样本的预测结果
    sample_img = test_data[:16]
    sample_pred = sess.run(tf.argmax(y, 1), feed_dict={x: sample_img})
    fig, axes = plt.subplots(2, 8, figsize=(14, 4))
    for k in range(16):
        ax = axes[k // 8][k % 8]
        ax.imshow(sample_img[k].reshape(w, h), cmap='gray')
        ax.set_title('pred %d / true %d' % (sample_pred[k], test_label[k]), fontsize=9)
        ax.axis('off')
    plt.tight_layout()
    plt.savefig('output/mnist_png_predictions.png', dpi=150)
    plt.close('all')

# 训练曲线
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
ax1.plot(range(1, 11), train_loss_hist, 'o-', label='train loss')
ax1.plot(range(1, 11), test_loss_hist, 's-', label='test loss')
ax1.set_xlabel('epoch'); ax1.set_ylabel('loss'); ax1.legend(); ax1.grid(alpha=0.3)
ax1.set_title('Loss per epoch')
ax2.plot(range(1, 11), train_acc_hist, 'o-', label='train acc')
ax2.plot(range(1, 11), test_acc_hist, 's-', label='test acc')
ax2.set_xlabel('epoch'); ax2.set_ylabel('accuracy'); ax2.legend(); ax2.grid(alpha=0.3)
ax2.set_title('Accuracy per epoch')
plt.tight_layout()
plt.savefig('output/mnist_png_curves.png', dpi=150)
print('图片已保存: output/mnist_png_curves.png, output/mnist_png_predictions.png')
