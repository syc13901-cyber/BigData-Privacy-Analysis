# -*- coding: utf-8 -*-
# 实验3：逻辑回归（NumPy + scipy.optimize 实现）
# 修改说明：
# 1.【修正】注释说“考试1得分35、考试2得分85”，但代码预测与画图用的是
#   [1, 35, 80]（80 与注释不符），统一修正为 85。
# 2.【修正】axes == None 改为 axes is None（原写法会触发数组的真值判断告警）。
# 3.【新增】为 minimize 提供 jac=gradient 梯度（原代码不传梯度时默认使用
#   Nelder-Mead 单纯形法，收敛慢且不保证精度）。
# 4.【新增】把注释掉的决策边界绘图代码补充完整，并把 plt.show() 改为保存图片。
# 5.【新增】输出训练集准确率。
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import minimize

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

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

##定义sigmoid函数
def sigmoid(z):
    return(1 / (1 + np.exp(-z)))

##定义损失函数
def costFunction(theta, X, y):
    m = y.size
    h = sigmoid(X.dot(theta))
    with np.errstate(divide='ignore', invalid='ignore'):   # 【新增】优化器试探极端点时
        J = -1.0*(1.0/m)*(np.log(h).T.dot(y)+np.log(1-h).T.dot(1-y))  # log(0)产生-inf → NaN，
    if np.isnan(J[0]):                                     # 由下面的分支返回inf，属正常处理
        return(np.inf)
    return J[0]

##定义梯度函数                                    # 【新增】
def gradient(theta, X, y):
    m = y.size
    h = sigmoid(X.dot(theta.reshape(-1, 1)))
    grad = (1.0/m)*X.T.dot(h-y)
    return(grad.flatten())

initial_theta = np.zeros(X.shape[1])
cost = costFunction(initial_theta, X, y)

print('Cost: \n', cost)

# #### 最小化损失函数
res = minimize(costFunction, initial_theta, args=(X, y), jac=gradient,
               options={'maxiter': 400})     # 【修改】传入梯度，加速收敛
print('res.x =', res.x)
print('迭代次数 nit =', res.nit)

# 训练集准确率                                     # 【新增】
p = sigmoid(X.dot(res.x)) >= 0.5
accuracy = 100.0 * np.mean(p == y.ravel())
print('训练集准确率 = %.2f%%' % accuracy)

# #### 考试1得分35，考试2得分85的同学通过概率有多高
out = sigmoid(res.x.T.dot(np.array([1, 35, 85])))   # 【修正】80 → 85
print('通过概率 \n', out)

# #### 画决策边界                                  # 【新增】启用被注释的绘图代码
plotData(data, 'Exam 1 score', 'Exam 2 score', 'Admitted', 'Not admitted')
plt.scatter(35, 85, s=60, c='r', marker='v', label='(35, 85)')
x1_min, x1_max = X[:, 1].min(), X[:, 1].max(),
x2_min, x2_max = X[:, 2].min(), X[:, 2].max(),
xx1, xx2 = np.meshgrid(np.linspace(x1_min, x1_max), np.linspace(x2_min, x2_max))
h = sigmoid(np.c_[np.ones((xx1.ravel().shape[0], 1)), xx1.ravel(), xx2.ravel()].dot(res.x))
h = h.reshape(xx1.shape)
plt.contour(xx1, xx2, h, [0.5], linewidths=1, colors='b')
plt.savefig('output/logit1_boundary.png', dpi=150)  # 【修改】show 改为 savefig
plt.close('all')
print('图片已保存: output/logit1_boundary.png')
