# TensorFlow 1.x 代码在 TensorFlow 2.x 环境下的运行方法

> 课程资料笔记（2026-09-28）。本课程提供的示例代码多写于 TensorFlow 1.x 时代，
> 本仓库第 1 次作业（K-means）与第 4 次作业（一元线性回归）的修复都基于此方法。

TensorFlow 2.x 提供了与 TensorFlow 1.x 兼容的 API，可以通过 `tf.compat.v1` 使用
TensorFlow 1.x 的语法和函数，保留原有的图模式（graph mode）写法：

```python
import tensorflow.compat.v1 as tf
tf.disable_v2_behavior()
```

`tf.disable_v2_behavior()` 会关闭 TF2 的即时执行（eager execution），使
`tf.placeholder`、`tf.Session`、`tf.train.GradientDescentOptimizer` 等 1.x 接口
恢复可用。

## 配套注意点（本仓库实际遇到的问题）

1. **已移除的模块**：`sklearn.datasets.samples_generator` 自 scikit-learn 0.24 起
   已删除，导入需改为 `sklearn.datasets`（见 `homework1-kmeans-clustering/`）；
   `tensorflow.contrib` 在 TF 2.x 中被整体移除，无法用 compat 方式找回，只能改用
   Keras 等价实现（见第 4 次作业实验 2）。
2. **弃用别名**：`tf.initialize_all_variables` 应改为 `tf.global_variables_initializer`。
3. **无界面环境**：`plt.show()` 不会弹窗，统一改为 `matplotlib.use('Agg')` +
   `plt.savefig()`。
4. **日志降噪**：设置环境变量 `TF_CPP_MIN_LOG_LEVEL=2`。
