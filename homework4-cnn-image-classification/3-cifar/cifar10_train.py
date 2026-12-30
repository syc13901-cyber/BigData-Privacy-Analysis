# Copyright 2015 The TensorFlow Authors. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ==============================================================================

"""A binary to train CIFAR-10 using a single GPU.

Accuracy:
cifar10_train.py achieves ~86% accuracy after 100K steps (256 epochs of
data) as judged by cifar10_eval.py.

Usage:
Please see the tutorial and website for how to download the CIFAR-10
data set, compile the program and train the model.

http://tensorflow.org/tutorials/deep_cnn/
"""
from __future__ import absolute_import
from __future__ import division
from __future__ import print_function

from datetime import datetime
import os.path
import time

import numpy as np
import tensorflow.compat.v1 as tf
tf.disable_v2_behavior()  # 【修改】以 TF1 兼容模式运行

import cifar10

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

FLAGS = tf.app.flags.FLAGS

tf.app.flags.DEFINE_string('train_dir', './train_out',
                           """Directory where to write event logs """
                           """and checkpoint.""")
tf.app.flags.DEFINE_integer('max_steps', 2000,
                            """Number of batches to run.""")
tf.app.flags.DEFINE_boolean('log_device_placement', False,
                            """Whether to log device placement.""")
tf.app.flags.DEFINE_integer('log_frequency', 10,
                            """How often to log results to the console.""")

tf.set_random_seed(42)  # 【新增】固定随机种子，保证结果可复现


def train():
  """Train CIFAR-10 for a number of steps."""
  with tf.Graph().as_default():
    global_step = tf.train.get_or_create_global_step()  # 【修改】contrib 已移除

    # Get images and labels for CIFAR-10.
    images, labels = cifar10.distorted_inputs()

    # Build a Graph that computes the logits predictions from the
    # inference model.
    logits = cifar10.inference(images)

    # Calculate loss.
    loss = cifar10.loss(logits, labels)

    # Build a Graph that trains the model with one batch of examples and
    # updates the model parameters.
    train_op = cifar10.train(loss, global_step)

    # 【修改】原代码使用 tf.train.MonitoredTrainingSession + StopAtStepHook 训练，
    # 在本机（Windows + 中文系统）下其检查点保存钩子会因 GBK/UTF-8 编码问题崩溃，
    # 且真实错误信息被编码异常掩盖。改为显式 Session 训练循环 + Saver 保存，
    # 训练逻辑（每步取一个 batch、按 max_steps 停止、保存含滑动平均的检查点）不变。
    saver = tf.train.Saver(max_to_keep=2)
    loss_log = []
    with tf.Session(config=tf.ConfigProto(
        log_device_placement=FLAGS.log_device_placement)) as sess:
      sess.run(tf.global_variables_initializer())
      coord = tf.train.Coordinator()
      threads = tf.train.start_queue_runners(sess=sess, coord=coord)
      try:
        for step in range(1, FLAGS.max_steps + 1):
          start_time = time.time()
          _, loss_value = sess.run([train_op, loss])
          duration = time.time() - start_time

          if step % FLAGS.log_frequency == 0:
            examples_per_sec = FLAGS.batch_size / duration
            sec_per_batch = float(duration)
            format_str = ('%s: step %d, loss = %.2f (%.1f examples/sec; %.3f sec/batch)')
            print(format_str % (datetime.now(), step, loss_value,
                                examples_per_sec, sec_per_batch))
          if step % 100 == 0 or step == 1:
            loss_log.append((step, float(loss_value)))
      finally:
        coord.request_stop()
        coord.join(threads)
      checkpoint_path = saver.save(sess, os.path.join(FLAGS.train_dir, 'model.ckpt'),
                                   global_step=global_step)
      print('模型已保存: %s' % checkpoint_path)

    # 保存损失曲线数据，供实验报告绘图
    out_dir = os.path.dirname(os.path.abspath(FLAGS.train_dir))
    csv_path = os.path.join(out_dir, 'cifar10_loss_log.csv')
    np.savetxt(csv_path, np.array(loss_log), delimiter=',', header='step,loss', comments='')
    print('损失记录已保存: %s' % csv_path)


def main(argv=None):  # pylint: disable=unused-argument
  cifar10.maybe_download_and_extract()
  if tf.gfile.Exists(FLAGS.train_dir):
    tf.gfile.DeleteRecursively(FLAGS.train_dir)
  tf.gfile.MakeDirs(FLAGS.train_dir)
  train()


if __name__ == '__main__':
  tf.app.run()
