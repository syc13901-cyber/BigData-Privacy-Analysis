# -*- coding: utf-8 -*-
# 用训练好的 CIFAR-10 检查点对测试集前 128 张图片做预测并可视化 16 张
import os
import numpy as np
import tensorflow.compat.v1 as tf
tf.disable_v2_behavior()
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import cifar10

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

FLAGS = tf.app.flags.FLAGS
tf.app.flags.DEFINE_string('checkpoint_dir', './train_out',
                           """Directory where to read model checkpoints.""")

CLASSES = ['airplane', 'automobile', 'bird', 'cat', 'deer',
           'dog', 'frog', 'horse', 'ship', 'truck']


def load_test_batch(path, num):
    """解析 CIFAR-10 binary test_batch（10000 张）中的前 num 张"""
    with open(path, 'rb') as f:
        raw = np.frombuffer(f.read(), dtype=np.uint8)
    raw = raw.reshape(-1, 1 + 3 * 32 * 32)
    labels = raw[:num, 0]
    images = raw[:num, 1:].reshape(num, 3, 32, 32).transpose(0, 2, 3, 1)
    return images.astype(np.float32), labels


def standardize(images):
    """与 cifar10_input.inputs 等价的预处理：中心裁剪 24x24 + 逐图标准化"""
    images = images[:, 4:28, 4:28, :]          # 32x32 中心裁剪为 24x24
    mean = images.mean(axis=(1, 2, 3), keepdims=True)
    std = images.std(axis=(1, 2, 3), keepdims=True)
    std = np.maximum(std, 1.0 / np.sqrt(24 * 24 * 3))
    return (images - mean) / std


def main():
    bs = FLAGS.batch_size             # 128
    batch_dir = os.path.join(FLAGS.data_dir, 'cifar-10-batches-bin')
    imgs, labels = load_test_batch(os.path.join(batch_dir, 'test_batch.bin'), bs)
    feed = standardize(imgs)

    with tf.Graph().as_default():
        placeholder = tf.placeholder(tf.float32, [bs, 24, 24, 3])
        logits = cifar10.inference(placeholder)
        variable_averages = tf.train.ExponentialMovingAverage(cifar10.MOVING_AVERAGE_DECAY)
        saver = tf.train.Saver(variable_averages.variables_to_restore())
        with tf.Session() as sess:
            ckpt = tf.train.get_checkpoint_state(FLAGS.checkpoint_dir)
            saver.restore(sess, ckpt.model_checkpoint_path)
            pred = sess.run(tf.argmax(logits, 1), feed_dict={placeholder: feed})

    acc = np.mean(pred == labels)
    print('前 %d 张测试图片准确率: %.4f' % (bs, acc))

    fig, axes = plt.subplots(2, 8, figsize=(14, 4.2))
    for k in range(16):
        ax = axes[k // 8][k % 8]
        ax.imshow(imgs[k].astype(np.uint8))
        color = 'green' if pred[k] == labels[k] else 'red'
        ax.set_title('%s\n(true %s)' % (CLASSES[pred[k]], CLASSES[labels[k]]),
                     fontsize=8, color=color)
        ax.axis('off')
    plt.tight_layout()
    plt.savefig('output/cifar10_predictions.png', dpi=150)
    print('图片已保存: output/cifar10_predictions.png')


if __name__ == '__main__':
    main()
