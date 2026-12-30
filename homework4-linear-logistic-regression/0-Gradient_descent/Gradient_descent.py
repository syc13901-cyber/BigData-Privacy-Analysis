# -*- coding: utf-8 -*-
# 实验0：梯度下降求解一元线性回归（纯 NumPy 实现）
# 修改说明：
# 1.【修正】原代码 error_function 中写作 (1./2*m)，由于运算优先级实际计算的是
#   m/2 而不是 1/(2m)，导致误差值被放大了 m*m/... 倍（本例中放大 400 倍），
#   正确写法应为 (1./(2*m))。
# 2.【新增】迭代计数与每 500 次迭代的中间结果打印，便于观察收敛过程。
# 3.【新增】记录损失值变化并绘制收敛曲线（保存为 output/loss_curve.png）。
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')          # 【新增】无界面环境绘图
import matplotlib.pyplot as plt

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Size of the points dataset.
m = 20

# Points x-coordinate and dummy value (x0, x1).
X0 = np.ones((m, 1))
X1 = np.arange(1, m+1).reshape(m, 1)
X = np.hstack((X0, X1))

# Points y-coordinate
y = np.array([
    3, 4, 5, 5, 2, 4, 7, 8, 11, 8, 12,
    11, 13, 13, 16, 17, 18, 17, 19, 21
]).reshape(m, 1)

# The Learning Rate alpha.
alpha = 0.01

def error_function(theta, X, y):
    '''Error function J definition.'''
    diff = np.dot(X, theta) - y
    # 【修正】原代码为 (1./2*m)，等价于 m/2；正确应为 1/(2*m)
    return (1./(2*m)) * np.dot(np.transpose(diff), diff)

def gradient_function(theta, X, y):
    '''Gradient of the function J definition.'''
    diff = np.dot(X, theta) - y
    return (1./m) * np.dot(np.transpose(X), diff)

def gradient_descent(X, y, alpha):
    '''Perform gradient descent.'''
    theta = np.array([1, 1]).reshape(2, 1)
    gradient = gradient_function(theta, X, y)
    count = 0                       # 【新增】迭代计数
    J_history = [error_function(theta, X, y)[0, 0]]   # 【新增】损失记录
    while not np.all(np.absolute(gradient) <= 1e-5):
        theta = theta - alpha * gradient
        gradient = gradient_function(theta, X, y)
        count += 1
        J_history.append(error_function(theta, X, y)[0, 0])
        if count % 500 == 0:        # 【新增】打印中间结果
            print('迭代 %5d 次: theta = %s, 梯度 = %s' %
                  (count, np.round(theta.ravel(), 6), np.round(gradient.ravel(), 8)))
    print('总共迭代了 %d 次' % count)
    return theta, J_history

optimal, J_history = gradient_descent(X, y, alpha)
print('optimal: \n', optimal)
print('The Error-function:', error_function(optimal, X, y)[0, 0])
print('最终模型: y = %.6f + %.6f * x' % (optimal[0, 0], optimal[1, 0]))

# 【新增】绘制损失收敛曲线与数据拟合效果
os.makedirs('output', exist_ok=True)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
ax1.plot(np.arange(len(J_history)), J_history, color='blue', lw=2)
ax1.set_xlabel('iteration')
ax1.set_ylabel('J(theta)')
ax1.set_title('Loss curve of gradient descent')
ax1.grid(alpha=0.3)

ax2.scatter(X[:, 1], y, c='k', marker='+', s=60, label='data points')
xs = np.linspace(0, 21, 100)
ax2.plot(xs, optimal[0, 0] + optimal[1, 0]*xs, 'r-', lw=2,
         label='y = %.4f + %.4f x' % (optimal[0, 0], optimal[1, 0]))
ax2.set_xlabel('x'); ax2.set_ylabel('y')
ax2.set_title('Fitting result')
ax2.legend(); ax2.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('output/loss_curve.png', dpi=150)
print('图片已保存: output/loss_curve.png')
