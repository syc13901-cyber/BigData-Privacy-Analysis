# -*- coding: utf-8 -*-
"""成员推断攻击：训练影子模型，再分别用阈值攻击和逻辑回归攻击判别样本是否为训练集成员"""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score


def confidence(probs, y):
    """模型对真实类别的置信度：预测概率矩阵中真实类别所在那一列的取值"""
    return probs[np.arange(len(y)), y]


class ThresholdAttack:
    """阈值攻击：真实类别置信度高于阈值 tau 判为成员，tau 在影子数据上选取（使优势率最大）"""

    def fit(self, s_member, s_non):
        vals = np.unique(np.concatenate([s_member, s_non]))
        cands = np.concatenate([[-np.inf], 0.5 * (vals[:-1] + vals[1:]), [np.inf]])
        sm, sn = np.sort(s_member), np.sort(s_non)
        tpr = 1.0 - np.searchsorted(sm, cands, side='right') / len(sm)
        fpr = 1.0 - np.searchsorted(sn, cands, side='right') / len(sn)
        self.tau = float(cands[np.argmax(tpr - fpr)])
        return self

    def predict(self, probs, y):
        return confidence(probs, y) > self.tau

    def score(self, probs, y):
        """攻击得分：得分越高越像训练集成员，用于绘制 ROC / 计算低误报率下的 TPR"""
        return confidence(probs, y)


def features(probs, y):
    """逻辑回归攻击使用的 4 维特征：真实类别置信度、最大类别置信度、预测熵、是否预测正确"""
    top = probs.max(axis=1)
    entropy = -(probs * np.log(probs + 1e-12)).sum(axis=1)
    correct = (probs.argmax(axis=1) == y).astype(np.float64)
    return np.column_stack([confidence(probs, y), top, entropy, correct])


class LRAttack:
    """逻辑回归攻击：把上述特征输入逻辑回归分类器，判别样本是成员还是非成员"""

    def fit(self, f_member, f_non):
        x = np.concatenate([f_member, f_non])
        y = np.concatenate([np.ones(len(f_member)), np.zeros(len(f_non))])
        self.clf = LogisticRegression(max_iter=3000, C=10.0, class_weight='balanced').fit(x, y)
        return self

    def predict(self, probs, y):
        return self.clf.predict(features(probs, y)) == 1

    def score(self, probs, y):
        """攻击得分：逻辑回归预测为成员的概率"""
        return self.clf.predict_proba(features(probs, y))[:, 1]


def tpr_at_fpr(member_scores, non_scores, fpr):
    """在给定误报率 FPR 下，成员样本被识别的比例（TPR）；阈值取非成员得分的(1-FPR)分位数"""
    tau = np.quantile(non_scores, 1.0 - fpr)
    return float(np.mean(member_scores > tau))


def fit_attacks(train_fn, data, seed=0, on_shadow=None):
    """
    用与目标模型相同的训练算法 train_fn(x, y, seed) 训练全部影子模型：
    影子模型自己的训练样本是"成员"，所有影子模型都没见过的 shadow_out 是"非成员"。
    两种攻击模型都只依赖影子模型的输出，不接触目标模型的训练数据。
    """
    f_mem, f_non, s_mem, s_non = [], [], [], []
    x_out, y_out = data['shadow_out']
    for k, (xs, ys) in enumerate(data['shadow_train']):
        if on_shadow:
            on_shadow(k)
        model = train_fn(xs, ys, seed + 101 + k)
        p_in, p_out = model.predict(xs), model.predict(x_out)
        f_mem.append(features(p_in, ys))
        f_non.append(features(p_out, y_out))
        s_mem.append(confidence(p_in, ys))
        s_non.append(confidence(p_out, y_out))
    s_mem, s_non = np.concatenate(s_mem), np.concatenate(s_non)
    return {'threshold': ThresholdAttack().fit(s_mem, s_non),
            'logistic': LRAttack().fit(np.concatenate(f_mem), np.concatenate(f_non))}


def evaluate_attacks(attacks, model, x_mem, y_mem, x_non, y_non):
    """
    在目标模型上评估攻击：
      TPR/FPR 为按最优阈值判定时的成员识别率与误报率；
      tpr@1%FPR、tpr@0.1%FPR 为低误报率下的识别率（实际隐私风险更贴近这一指标）；
      AUC 为攻击得分区分成员与非成员的能力。
    """
    p_mem, p_non = model.predict(x_mem), model.predict(x_non)
    result = {}
    for name, attack in attacks.items():
        sm, sn = attack.score(p_mem, y_mem), attack.score(p_non, y_non)
        tpr = float(attack.predict(p_mem, y_mem).mean())
        fpr = float(attack.predict(p_non, y_non).mean())
        result[name] = {'tpr': tpr, 'fpr': fpr,
                        'acc': 0.5 * (tpr + 1.0 - fpr),      # 成员与非成员数量相等时的攻击准确率
                        'advantage': tpr - fpr,               # 优势率：衡量攻击者超过随机猜测的程度
                        'auc': float(roc_auc_score(np.r_[np.ones(len(sm)), np.zeros(len(sn))],
                                                   np.r_[sm, sn])),
                        'tpr1': tpr_at_fpr(sm, sn, 0.01),
                        'tpr10': tpr_at_fpr(sm, sn, 0.10),
                        'tpr01': tpr_at_fpr(sm, sn, 0.001)}
    return result
