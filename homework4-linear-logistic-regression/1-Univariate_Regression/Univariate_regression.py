# -*- coding: utf-8 -*-
# 实验1：一元线性回归（TensorFlow 实现）
# 修改说明：
# 1.【修改】原代码基于 TensorFlow 1.x（tf.placeholder / tf.Session /
#   tf.train.GradientDescentOptimizer / tf.initialize_all_variables 等），
#   这些接口在 TensorFlow 2.x 中已被移除。按课程提供的方法改用
#   tensorflow.compat.v1 并关闭 TF2 即时执行模式，主体逻辑不变。
# 2.【修改】原代码把 graph 和日志写到 /home/ubuntu/linear（原作者的 Linux
#   目录），本机不存在该路径，改为当前目录下的 ./logs/linear。
# 3.【修改】plt.show() 在无界面环境下无法弹出窗口，改为 plt.savefig() 保存图片。
# 4.【修改】结尾散点图与拟合直线原来画在两个不同的 figure 上（先 scatter 再
#   plt.figure()），已合并到同一张图，便于对比。
# 5.【新增】固定随机种子、训练结束后计算整个训练集的 MSE，并对 3 个测试点做预测。
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'      # 【新增】减少 TF 启动日志
import matplotlib
matplotlib.use('Agg')                         # 【新增】无界面环境绘图
import matplotlib.pyplot as plt               # import matplotlib
import numpy as np                            # import numpy
import tensorflow.compat.v1 as tf             # 【修改】原为 import tensorflow as tf

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
tf.disable_v2_behavior()                      # 【修改】启用 1.x 图模式

np.random.seed(42)                            # 【新增】保证结果可复现

trX = np.linspace(-1, 1, 101) #Create a linear space of 101 points between -1 and 1
trY = 2 * trX + np.random.randn(*trX.shape) * 0.4 + 0.2 #Create The y function based on the x axis, create a y value which is approximately linear but with some random noise
plt.figure() # Create a new figure
plt.scatter(trX,trY) #Plot a scatter draw of the random datapoints
plt.plot (trX, .2 + 2 * trX, color='yellow', label = "The approximately ") # Draw one line with the line function
my_x_ticks = np.arange(-1, 1.5, 0.5)
my_y_ticks = np.arange(-4, 4, 1)
plt.xticks(my_x_ticks)
plt.yticks(my_y_ticks)
plt.legend()
plt.savefig('./myimages/scatter.png', format='png')   # 【修改】show 改为 savefig
plt.close('all')

X = tf.placeholder("float", name="X") # create symbolic variables
Y = tf.placeholder("float", name = "Y")

with tf.name_scope("Model"):

    def model(X, w, b):
        return tf.multiply(X, w) + b # We just define the line as X*w + b0

    w = tf.Variable(-1.0, name="b0") # create a shared variable
    b = tf.Variable(-2.0, name="b1") # create a shared variable
    y_model = model(X, w, b)


with tf.name_scope("CostFunction"):
    cost = (tf.pow(Y-y_model, 2)) # use sqr error for cost function

train_op = tf.train.GradientDescentOptimizer(0.005).minimize(cost)


sess = tf.Session()
init = tf.global_variables_initializer()      # 【修改】initialize_all_variables 已弃用
logdir = './logs/linear'                      # 【修改】原路径 /home/ubuntu/linear 不存在
tf.train.write_graph(sess.graph, logdir, 'graph.pbtxt')
cost_op = tf.summary.scalar("loss", cost)
merged = tf.summary.merge_all()
sess.run(init)
writer = tf.summary.FileWriter(logdir, sess.graph)

for i in range(50):
    for (x, y) in zip(trX, trY):
        sess.run(train_op, feed_dict={X: x, Y: y})
        summary_str = sess.run(cost_op, feed_dict={X: x, Y: y})
        writer.add_summary(summary_str, i)
    b0temp=b.eval(session=sess)
    b1temp=w.eval(session=sess)
    plt.figure() # Create a new figure
    plt.plot (trX, b0temp + b1temp * trX,color='red' )
    plt.plot (trX, sess.run(b) + trX * sess.run(w), color='blue')
    plt.plot (trX, .2 + 2 * trX, color='yellow', label = "The approximately ") # Draw one line with the line function of Original-line
    plt.scatter(trX,trY)  #Plot a scatter draw of the random datapoints
    plt.title('epoch %d' % (i+1))             # 【新增】标注训练轮次

    my_x_ticks = np.arange(-1, 1.5, 0.5)
    my_y_ticks = np.arange(-4, 4, 1)
    plt.xticks(my_x_ticks)
    plt.yticks(my_y_ticks)
    plt.savefig('./myimages/'+"line" + str(i) +".png", format='png')
    plt.close('all')

print('w =', sess.run(w)) # Should be around 2
print('b =', sess.run(b)) #Should be around 0.2

# 【新增】整个训练集上的均方误差与测试点预测
pred = sess.run(y_model, feed_dict={X: trX})
mse = np.mean((trY - pred) ** 2)
print('训练集 MSE = %.4f' % mse)
for tx in (-0.5, 0.0, 0.5):
    py = sess.run(y_model, feed_dict={X: tx})
    print('x = %+.1f  预测 y = %.4f  期望 y = %.4f  误差 = %.4f' % (tx, py, 2*tx+0.2, abs(py-(2*tx+0.2))))

plt.figure() # Create a new figure
plt.scatter(trX,trY)
plt.plot(trX, sess.run(b) + trX * sess.run(w), color='blue', label='fitted line')
plt.plot(trX, .2 + 2 * trX, color='yellow', label='true line')
my_x_ticks = np.arange(-1, 1.5, 0.5)
my_y_ticks = np.arange(-4, 4, 1)
plt.xticks(my_x_ticks)
plt.yticks(my_y_ticks)
plt.legend()

plt.savefig('./myimages/'+"line-end.png", format='png')
plt.close('all')
writer.close()
sess.close()                                  # 【新增】释放会话资源
print('图片已保存到 ./myimages/（共50轮 + 最终结果）')
