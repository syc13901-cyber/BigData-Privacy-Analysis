# -*- coding: utf-8 -*-
# 实验5：逻辑斯特回归 + 正则化（多项式特征映射）
# 修改说明：
# 1.【修改】删除 get_ipython().run_line_magic('matplotlib', 'inline')——该行
#   只能在 IPython/Jupyter 环境执行，以 .py 脚本方式运行会直接 NameError。
# 2.【修改】删除 pandas 已废弃的 display.notebook_repr_html 选项设置。
# 3.【修正】axes == None 改为 axes is None。
# 4.【新增】plt.show() 全部改为 plt.savefig()，保存 4 张结果图；
#    补充打印最优参数、预测概率与三个 lambda 下的准确率，便于写入实验报告。
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from scipy.optimize import minimize
from sklearn.preprocessing import PolynomialFeatures

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', 150)
pd.set_option('display.max_seq_items', None)

os.makedirs('output', exist_ok=True)


def loaddata(file, delimeter):
    data = np.loadtxt(file, delimiter=delimeter)
    print('Dimensions: ', data.shape)
    print(data[1:10, :])
    return(data)


def plotData(data, label_x, label_y, label_pos, label_neg, axes=None):
    # 获得正负样本的下标(即哪些是正样本，哪些是负样本)
    neg = data[:, 2] == 0
    pos = data[:, 2] == 1

    if axes is None:                        # 【修正】== 改为 is
        axes = plt.gca()
    axes.scatter(data[pos][:, 0], data[pos][:, 1], marker='+', c='k', s=60, linewidth=2, label=label_pos)
    axes.scatter(data[neg][:, 0], data[neg][:, 1], c='y', s=60, label=label_neg)
    axes.set_xlabel(label_x)
    axes.set_ylabel(label_y)
    axes.legend(frameon=True, fancybox=True)


# ### 逻辑斯特回归

data = loaddata('data1.txt', ',')

X = np.c_[np.ones((data.shape[0], 1)), data[:, 0:2]]
y = np.c_[data[:, 2]]

# 数据分布图                                    # 【新增】保存图片
plotData(data, 'Exam 1 score', 'Exam 2 score', 'Pass', 'Fail')
plt.savefig('output/logit2_data1.png', dpi=150)
plt.close('all')


#定义sigmoid函数
def sigmoid(z):
    return(1 / (1 + np.exp(-z)))


#定义损失函数
def costFunction(theta, X, y):
    m = y.size
    h = sigmoid(X.dot(theta))
    J = -1.0*(1.0/m)*(np.log(h).T.dot(y)+np.log(1-h).T.dot(1-y))
    if np.isnan(J[0]):
        return(np.inf)
    return J[0]


#求解梯度
def gradient(theta, X, y):
    m = y.size
    h = sigmoid(X.dot(theta.reshape(-1, 1)))
    grad = (1.0/m)*X.T.dot(h-y)
    return(grad.flatten())


initial_theta = np.zeros(X.shape[1])
cost = costFunction(initial_theta, X, y)
grad = gradient(initial_theta, X, y)
print('Cost: \n', cost)
print('Grad: \n', grad)


# #### 最小化损失函数
res = minimize(costFunction, initial_theta, args=(X, y), jac=gradient, options={'maxiter': 400})
print('res.x =', res.x)                       # 【新增】打印最优参数


# #### 做一下预测吧
def predict(theta, X, threshold=0.5):
    p = sigmoid(X.dot(theta.T)) >= threshold
    return(p.astype('int'))


# #### 考试1得分45，考试2得分85的同学通过概率有多高
p4585 = sigmoid(np.array([1, 45, 85]).dot(res.x.T))      # 【新增】打印结果
print('(45, 85) 的通过概率 = %.4f' % p4585)
acc1 = 100.0*np.mean(predict(res.x, X) == y.ravel())     # 【新增】准确率
print('data1.txt 训练集准确率 = %.2f%%' % acc1)


# #### 画决策边界
plt.scatter(45, 85, s=60, c='r', marker='v', label='(45, 85)')
plotData(data, 'Exam 1 score', 'Exam 2 score', 'Admitted', 'Not admitted')
x1_min, x1_max = X[:, 1].min(), X[:, 1].max(),
x2_min, x2_max = X[:, 2].min(), X[:, 2].max(),
xx1, xx2 = np.meshgrid(np.linspace(x1_min, x1_max), np.linspace(x2_min, x2_max))
h = sigmoid(np.c_[np.ones((xx1.ravel().shape[0], 1)), xx1.ravel(), xx2.ravel()].dot(res.x))
h = h.reshape(xx1.shape)
plt.contour(xx1, xx2, h, [0.5], linewidths=1, colors='b')
plt.savefig('output/logit2_boundary.png', dpi=150)       # 【修改】保存图片
plt.close('all')


# ### 加正则化项的逻辑斯特回归

data2 = loaddata('data2.txt', ',')

# 拿到X和y
y = np.c_[data2[:, 2]]
X = data2[:, 0:2]


# 画个图
plotData(data2, 'Microchip Test 1', 'Microchip Test 2', 'y = 1', 'y = 0')
plt.savefig('output/logit2_data2.png', dpi=150)          # 【新增】保存图片
plt.close('all')


# #### 多项式特征出来(最高6阶)
poly = PolynomialFeatures(6)
XX = poly.fit_transform(data2[:, 0:2])
# 看看形状(特征映射后x有多少维了)
print('多项式特征映射后维度: ', XX.shape)   # 【新增】打印形状


# 定义损失函数
def costFunctionReg(theta, reg, *args):
    m = y.size
    h = sigmoid(XX.dot(theta))
    J = -1.0*(1.0/m)*(np.log(h).T.dot(y)+np.log(1-h).T.dot(1-y)) + (reg/(2.0*m))*np.sum(np.square(theta[1:]))
    if np.isnan(J[0]):
        return(np.inf)
    return(J[0])


def gradientReg(theta, reg, *args):
    m = y.size
    h = sigmoid(XX.dot(theta.reshape(-1, 1)))
    grad = (1.0/m)*XX.T.dot(h-y) + (reg/m)*np.r_[[[0]], theta[1:].reshape(-1, 1)]
    return(grad.flatten())


initial_theta = np.zeros(XX.shape[1])
print('初始theta下正则化损失 J =', costFunctionReg(initial_theta, 1, XX, y))

fig, axes = plt.subplots(1, 3, sharey=True, figsize=(17, 5))

# 决策边界，分别来看正则化系数lambda太大太小分别会出现什么情况
# Lambda = 0 : 就是没有正则化，这样的话，就过拟合咯
# Lambda = 1 : 这才是正确的打开方式
# Lambda = 100 : 正则化项太激进，导致基本就没拟合出决策边界

results = []                                 # 【新增】记录结果
for i, C in enumerate([0.0, 1.0, 100.0]):
    # 最优化 costFunctionReg
    res2 = minimize(costFunctionReg, initial_theta, args=(C, XX, y), jac=gradientReg, options={'maxiter': 3000})

    # 准确率
    accuracy = 100.0*sum(predict(res2.x, XX) == y.ravel())/y.size
    results.append((C, accuracy, res2.fun[0] if hasattr(res2.fun, '__len__') else res2.fun))

    # 对X,y的散列绘图
    plotData(data2, 'Microchip Test 1', 'Microchip Test 2', 'y = 1', 'y = 0', axes.flatten()[i])

    # 画出决策边界
    x1_min, x1_max = X[:, 0].min(), X[:, 0].max(),
    x2_min, x2_max = X[:, 1].min(), X[:, 1].max(),
    xx1, xx2 = np.meshgrid(np.linspace(x1_min, x1_max), np.linspace(x2_min, x2_max))
    h = sigmoid(poly.fit_transform(np.c_[xx1.ravel(), xx2.ravel()]).dot(res2.x))
    h = h.reshape(xx1.shape)
    axes.flatten()[i].contour(xx1, xx2, h, [0.5], linewidths=1, colors='g')
    axes.flatten()[i].set_title('Train accuracy {}% with Lambda = {}'.format(np.round(accuracy, decimals=2), C))

plt.tight_layout()
plt.savefig('output/logit2_regularization.png', dpi=150) # 【新增】保存图片
plt.close('all')

# 【新增】汇总输出
print('\n不同正则化系数 lambda 的结果：')
for C, acc, J in results:
    print('  lambda = %-6g  训练准确率 = %.2f%%  损失 J = %.4f' % (C, acc, float(J)))
print('图片已保存: output/logit2_*.png')
