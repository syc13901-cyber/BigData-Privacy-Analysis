# -*- coding: utf-8 -*-
"""准备本次 CNN 作业三套实验所需的数据（完全离线，来源为本仓库的 final-project/data）。

- 实验 1（MNIST PNG）：把 MNIST idx 图像**反色**后写成 28x28 灰度 PNG，
  目录为 1-mnist/mnist/{train,test}/<label>/<index:05d>.png；
  课程提供的 PNG 版本正是这种白底黑字格式（已逐像素核对）。
- 实验 2（MNIST idx）：把 4 个 idx.gz 复制到 2-mnist-alt/MNISTdata/。
- 实验 3（CIFAR-10）：把 6 个 binary batch 复制到
  3-cifar/cifar10_data/cifar-10-batches-bin/。

用法（在任意目录执行均可）：
    python homework4-cnn-image-classification/prepare_data.py
"""
import argparse
import gzip
import os
import shutil
import struct

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
DEFAULT_DATA_DIR = os.path.join(REPO, "final-project", "data")

MNIST_FILES = [
    "t10k-images-idx3-ubyte.gz",
    "t10k-labels-idx1-ubyte.gz",
    "train-images-idx3-ubyte.gz",
    "train-labels-idx1-ubyte.gz",
]
CIFAR_FILES = [
    "data_batch_1.bin",
    "data_batch_2.bin",
    "data_batch_3.bin",
    "data_batch_4.bin",
    "data_batch_5.bin",
    "test_batch.bin",
]


def read_idx_images(path):
    """读取 MNIST idx3 图像文件，返回 uint8 数组 (N, 28, 28)。"""
    with gzip.open(path, "rb") as f:
        magic, num, rows, cols = struct.unpack(">IIII", f.read(16))
        if magic != 2051:
            raise ValueError("不是 MNIST idx3 图像文件: %s" % path)
        return np.frombuffer(f.read(), dtype=np.uint8).reshape(num, rows, cols)


def read_idx_labels(path):
    """读取 MNIST idx1 标签文件，返回 uint8 数组 (N,)。"""
    with gzip.open(path, "rb") as f:
        magic, num = struct.unpack(">II", f.read(8))
        if magic != 2049:
            raise ValueError("不是 MNIST idx1 标签文件: %s" % path)
        return np.frombuffer(f.read(), dtype=np.uint8)


def export_png_split(images, labels, out_dir):
    """按类别目录写出白底黑字的 28x28 PNG，文件名与原始 idx 索引一致。"""
    written = 0
    for index, (image, label) in enumerate(zip(images, labels)):
        label_dir = os.path.join(out_dir, str(int(label)))
        os.makedirs(label_dir, exist_ok=True)
        path = os.path.join(label_dir, "%05d.png" % index)
        if not os.path.exists(path):
            Image.fromarray(255 - image, mode="L").save(path)
            written += 1
    return written


def copy_files(source_dir, target_dir, names):
    os.makedirs(target_dir, exist_ok=True)
    for name in names:
        src = os.path.join(source_dir, name)
        if not os.path.isfile(src):
            raise FileNotFoundError("缺少数据文件: %s" % src)
        shutil.copy2(src, os.path.join(target_dir, name))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-dir",
        default=DEFAULT_DATA_DIR,
        help="包含 MNIST/ 与 cifar10/ 的数据目录（默认: final-project/data）",
    )
    args = parser.parse_args()
    data_dir = os.path.abspath(args.data_dir)
    mnist_dir = os.path.join(data_dir, "MNIST")
    cifar_dir = os.path.join(data_dir, "cifar10")

    print("数据来源:", data_dir)

    # 实验 2：复制 MNIST idx 文件
    copy_files(mnist_dir, os.path.join(HERE, "2-mnist-alt", "MNISTdata"), MNIST_FILES)
    print("已准备实验 2 的 MNIST idx 数据 -> 2-mnist-alt/MNISTdata/")

    # 实验 1：从 idx 还原课程使用的 MNIST PNG 数据集
    train_images = read_idx_images(os.path.join(mnist_dir, "train-images-idx3-ubyte.gz"))
    train_labels = read_idx_labels(os.path.join(mnist_dir, "train-labels-idx1-ubyte.gz"))
    test_images = read_idx_images(os.path.join(mnist_dir, "t10k-images-idx3-ubyte.gz"))
    test_labels = read_idx_labels(os.path.join(mnist_dir, "t10k-labels-idx1-ubyte.gz"))
    png_root = os.path.join(HERE, "1-mnist", "mnist")
    n_train = export_png_split(train_images, train_labels, os.path.join(png_root, "train"))
    n_test = export_png_split(test_images, test_labels, os.path.join(png_root, "test"))
    print("已准备实验 1 的 MNIST PNG 数据 -> 1-mnist/mnist/（本次新写入 %d 张，训练 60000 / 测试 10000）"
          % (n_train + n_test))

    # 实验 3：复制 CIFAR-10 binary 文件
    copy_files(
        cifar_dir,
        os.path.join(HERE, "3-cifar", "cifar10_data", "cifar-10-batches-bin"),
        CIFAR_FILES,
    )
    print("已准备实验 3 的 CIFAR-10 数据 -> 3-cifar/cifar10_data/cifar-10-batches-bin/")
    print("全部数据准备完成。")


if __name__ == "__main__":
    main()
