# -*- coding: utf-8 -*-
"""数据读取与实验数据划分"""
import gzip
import os
import struct

import numpy as np

MNIST_FILES = {
    'train_x': 'train-images-idx3-ubyte.gz',
    'train_y': 'train-labels-idx1-ubyte.gz',
    'test_x': 't10k-images-idx3-ubyte.gz',
    'test_y': 't10k-labels-idx1-ubyte.gz',
}


def _read_idx(path):
    """解析 MNIST 官方 idx 格式文件，返回 (图像矩阵, 标签向量)"""
    with gzip.open(path, 'rb') as f:
        magic, num = struct.unpack('>II', f.read(8))
        if magic == 2051:                      # 图像文件：每张 28×28=784 个字节
            rows, cols = struct.unpack('>II', f.read(8))
            data = np.frombuffer(f.read(), dtype=np.uint8)
            return data.reshape(num, rows * cols).astype(np.float32) / 255.0, None
        return None, np.frombuffer(f.read(), dtype=np.uint8).astype(np.int64)


def load_mnist(folder):
    """读取 MNIST 数据集，图像像素归一化到 [0,1]"""
    x_train, _ = _read_idx(os.path.join(folder, MNIST_FILES['train_x']))
    _, y_train = _read_idx(os.path.join(folder, MNIST_FILES['train_y']))
    x_test, _ = _read_idx(os.path.join(folder, MNIST_FILES['test_x']))
    _, y_test = _read_idx(os.path.join(folder, MNIST_FILES['test_y']))
    return x_train, y_train, x_test, y_test


def make_datasets(x_train, y_train, n_target=10000, n_target_out=10000,
                  n_shadow=4, n_shadow_train=8000, n_shadow_out=8000, n_val=0, seed=2026):
    """
    把 60000 个训练样本互不重叠地划分为攻击评估所需的数据集：
      target_train  目标模型的训练集（评估时作为"成员"）
      target_out    目标模型从未见过的样本（评估时作为"非成员"）
      shadow_train  各影子模型的训练集
      shadow_out    所有影子模型都没见过的样本
    官方测试集不参与划分，只用于评估模型的分类精度。
    """
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(x_train))

    def take(start, end):
        idx = order[start:end]
        return x_train[idx], y_train[idx]

    data = {}
    p = 0
    data['target_train'] = take(p, p + n_target); p += n_target
    data['target_out'] = take(p, p + n_target_out); p += n_target_out
    data['shadow_train'] = []
    for _ in range(n_shadow):
        data['shadow_train'].append(take(p, p + n_shadow_train)); p += n_shadow_train
    data['shadow_out'] = take(p, p + n_shadow_out)
    if n_val:
        data['val'] = take(p, p + n_val)      # 仅用于选择 DP 超参数，不参与成员/非成员评估
    return data


def load_cifar10(folder):
    """读取 CIFAR-10 二进制格式的数据集（50000 训练 / 10000 测试，每张 32×32×3），像素归一化到 [0,1]"""
    def read(name):
        raw = np.fromfile(os.path.join(folder, name), dtype=np.uint8).reshape(-1, 3073)
        return raw[:, 1:].astype(np.float32) / 255.0, raw[:, 0].astype(np.int64)
    parts = [read('data_batch_%d.bin' % i) for i in range(1, 6)]
    x_test, y_test = read('test_batch.bin')
    return (np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts]),
            x_test, y_test)
