# -*- coding: utf-8 -*-
# 实验4：手写 LogisticRegression 类（NumPy 梯度下降实现）
# 修改说明：
# 1.【新增】固定随机种子，保证每次运行结果一致（原代码随机生成样本）。
# 2.【新增】最大迭代次数保护（max_iter），原代码理论上可能无限循环。
# 3.【新增】对 sigmoid 输出做裁剪（clip），避免 log(0) 产生 inf/NaN 告警。
# 4.【新增】拓展部分：用该类在实验3的真实数据 data1.txt（标准化后）上训练，
#    并输出准确率与损失曲线，与 scipy 求解结果互相印证。
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

class LogisticRegression:
    def __init__(self, m, n, X, y, alpha, iterThreshold, max_iter=10000):
        """
        构造函数：初始化成员变量
        :param m: 记录数量（int）
        :param n: 特征数量（int）
        :param X: 记录矩阵（n*m）（float）
        :param y: 类别向量（1*m）（取值范围：0或1）
        :param alpha: 更新速率（float）
        :param iterThreshold: 梯度下降迭代停止条件（float）
        :param max_iter: 最大迭代次数（int）          # 【新增】
        :var w: 参数向量（n*1）（float）
        :var b: 参数（float）
        """
        self.m = m
        self.n = n
        self.X = X
        self.y = y
        self.alpha = alpha
        self.iterThreshold = iterThreshold
        self.max_iter = max_iter
        self.w = np.zeros((n, 1))
        self.b = 0
        self.J_history = []                       # 【新增】记录损失用于画曲线
        return

    def train(self):
        """
        训练：使用数据进行训练，使用梯度下降进行迭代使得损失值不断下降直到小于设定的迭代停止条件
        :return:训练完成后得到最优的w和b
        """
        JLast = -1  # 用来存放上一次迭代的损失值。用-1是因为损失值>=0
        count = 0  # 迭代次数
        while True:
            count += 1
            if count > self.max_iter:             # 【新增】最大迭代次数保护
                print('达到最大迭代次数 %d，停止训练' % self.max_iter)
                break
            J = 0  # 损失值
            dw = np.zeros((self.n, 1))  # a对w的导数（n*1）
            db = 0  # a对b的导数
            Z = np.dot(self.w.T, self.X) + self.b  # Z=wT*X+b
            a = 1 / (1 + np.exp(-Z))  # Sigmoid函数
            a = np.clip(a, 1e-12, 1 - 1e-12)      # 【新增】数值稳定性：避免 log(0)
            J += -(np.dot(self.y, np.log(a).T) + np.dot(1 - self.y, np.log(1 - a).T))  # 损失函数的计算
            dz = a - self.y  # a对z的导数（m*1）
            dw += np.dot(self.X, dz.T)
            db += np.sum(dz, axis=1)
            J /= self.m  # 平均损失
            dw /= self.m
            db /= self.m
            self.w -= self.alpha * dw
            self.b -= self.alpha * db
            if count % 500 == 0 or count == 1:    # 【修改】降低打印频率，避免刷屏
                print("第" + str(count) + "次梯度下降的损失值J：" + str(J))
            self.J_history.append(float(J.ravel()[0]))
            if np.abs(J - JLast) < self.iterThreshold and JLast > 0:
                break
            JLast = J
        print('共迭代 %d 次' % count)
        return self.w, self.b

    def predict(self, x):
        """
        预测:对新的记录进行预测，给出预测的类别
        :param x:需要进行预测的一条记录（n*1）
        :return:如果预测出的概率大于0.5就返回类别1，小于等于0.5就返回类别0
        """
        result = np.dot(self.w.T, x) + self.b
        result = 1 / (1 + np.exp(-result))
        if result > 0.5:
            return 1
        else:
            return 0

    def predict_prob(self, X):                    # 【新增】批量预测概率（拓展用）
        Z = np.dot(self.w.T, X) + self.b
        return 1 / (1 + np.exp(-Z))

if __name__ == '__main__':
    np.random.seed(0)                             # 【新增】固定随机种子
    m = 3  # 样本个数
    n = 2  # 样本特征数
    X = np.random.rand(m * n)  # 随机生成样本
    X = X.reshape(n, m)  # 转成n行m列
    y = np.random.randint(0, 2, (1, m))  # 1行m列的y向量（y属于0或1）
    alpha = 0.1  # 设置更新速率
    iterThreshold = 0.00001  # 设置迭代停止条件
    lr = LogisticRegression(m, n, X, y, alpha, iterThreshold)
    lr.train()
    print('训练得到 w =\n', lr.w, '\n b =', lr.b)
    x_new = np.array([np.random.rand(1), np.random.rand(1)])
    print('对新样本 %s 的预测类别为: %d' % (x_new.ravel(), lr.predict(x_new)))

    # ================= 拓展：在真实数据集 data1.txt 上训练 =================
    print('\n========== 拓展：用本类训练真实数据 data1.txt ==========')
    data = np.loadtxt('data1.txt', delimiter=',')
    Xr = data[:, 0:2].T                           # (2, m)
    yr = data[:, 2].reshape(1, -1)                # (1, m)
    # 特征标准化：原始分数 30~100，量纲大，直接训练梯度爆炸、收敛极慢
    mu = Xr.mean(axis=1, keepdims=True)
    sigma = Xr.std(axis=1, keepdims=True)
    Xr_s = (Xr - mu) / sigma
    lr2 = LogisticRegression(Xr_s.shape[1], Xr_s.shape[0], Xr_s, yr,
                             alpha=0.5, iterThreshold=1e-7, max_iter=20000)
    lr2.train()
    prob = lr2.predict_prob(Xr_s)
    acc = 100.0 * np.mean((prob >= 0.5).astype(int) == yr)
    print('真实数据训练集准确率 = %.2f%%' % acc)
    # 预测：考试1=35分、考试2=85分（先标准化再预测）
    xq = np.array([[35.0], [85.0]])
    xq_s = (xq - mu) / sigma
    print('考试1=35分、考试2=85分 的通过概率 = %.4f（预测类别 %d）'
          % (lr2.predict_prob(xq_s)[0, 0], lr2.predict(xq_s)))

    # 损失曲线
    os.makedirs('output', exist_ok=True)
    plt.figure(figsize=(7, 4.5))
    plt.plot(lr2.J_history, color='blue', lw=1.5)
    plt.xlabel('iteration'); plt.ylabel('J(w, b)')
    plt.title('Loss curve on data1.txt')
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig('output/handmade_logit_loss.png', dpi=150)
    plt.close('all')
    print('图片已保存: output/handmade_logit_loss.png')
