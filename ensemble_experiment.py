# -*- coding: utf-8 -*-
"""
模式识别与机器学习 — 集成学习作业 Q4
USPS 数据集上的集成学习实验

实验流程:
1. 加载 USPS 数据集，留出 20% 作为测试集
2. 训练 5 个基分类器：LR, QDF, CART, MLP(small), MLP(large)
3. 评估各分类器单独性能
4. 5 分类器集成：简单平均法 + Stacking 加权平均法
5. 基于 Double Fault 度量选择最优 3 分类器组合
6. 3 分类器集成：简单平均法 + Stacking 加权平均法
7. 输出 LaTeX 表格格式的结果

环境要求: Python 3.x, numpy, scipy, scikit-learn, pandas
"""

import numpy as np
import pandas as pd
from sklearn.datasets import fetch_openml
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.discriminant_analysis import QuadraticDiscriminantAnalysis
from sklearn.tree import DecisionTreeClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score
from itertools import combinations
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# 1. 数据加载与预处理
# ============================================================
print("=" * 60)
print("加载 USPS 数据集...")
print("=" * 60)

# USPS 数据集可从 OpenML 获取 (ID: 41082)
# 数据集: 9298 样本, 256 特征 (16x16 像素), 10 类 (0-9)
try:
    usps = fetch_openml(name='USPS', version=1, parser='auto', as_frame=False)
    X, y_raw = usps.data, usps.target
    print(f"成功从 OpenML 加载 USPS 数据集: {X.shape[0]} 样本, {X.shape[1]} 特征")
except Exception as e:
    print(f"OpenML 加载失败 ({e})，尝试备用方案...")
    # 备用: 使用 sklearn digits 数据集 (8x8, 1797 样本) 或直接下载
    from sklearn.datasets import load_digits
    digits = load_digits()
    X, y_raw = digits.data, digits.target
    print(f"警告: 使用 digits 数据集替代 ({X.shape[0]} 样本, {X.shape[1]} 特征)")

# 确保标签为整数
le = LabelEncoder()
y = le.fit_transform(y_raw)
n_classes = len(np.unique(y))
print(f"类别数: {n_classes}")

# 划分训练集(80%) 和测试集(20%)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"训练集: {X_train.shape[0]} 样本, 测试集: {X_test.shape[0]} 样本")

# 标准化特征（对 LR 和 MLP 很重要）
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ============================================================
# 2. 定义 & 训练 5 个基分类器
# ============================================================
print("\n" + "=" * 60)
print("训练 5 个基分类器...")
print("=" * 60)

classifiers = {}
clf_names = []

# 分类器 1: 线性分类器 — Logistic Regression
print("\n[1/5] 训练 Logistic Regression...")
lr = LogisticRegression(
    solver='lbfgs', max_iter=2000, C=1.0, random_state=42
)
lr.fit(X_train_scaled, y_train)
classifiers['Logistic Regression'] = lr
clf_names.append('Logistic Regression')

# 分类器 2: 二次判别函数 (QDF)
print("[2/5] 训练 Quadratic Discriminant Analysis...")
# QDF 在高维数据上需要正则化
qdf = QuadraticDiscriminantAnalysis(reg_param=0.1)
qdf.fit(X_train_scaled, y_train)
classifiers['QDF'] = qdf
clf_names.append('QDF')

# 分类器 3: 决策树 (CART)
print("[3/5] 训练 Decision Tree (CART)...")
cart = DecisionTreeClassifier(
    max_depth=10, min_samples_split=5,
    min_samples_leaf=2, random_state=42
)
cart.fit(X_train_scaled, y_train)
classifiers['CART'] = cart
clf_names.append('CART')

# 分类器 4: MLP (较小隐层)
print("[4/5] 训练 MLP (hidden=(64,))...")
mlp_small = MLPClassifier(
    hidden_layer_sizes=(64,), activation='relu',
    solver='adam', max_iter=500, random_state=42,
    early_stopping=True, validation_fraction=0.1,
    n_iter_no_change=10
)
mlp_small.fit(X_train_scaled, y_train)
classifiers['MLP(64)'] = mlp_small
clf_names.append('MLP(64)')

# 分类器 5: MLP (较大隐层)
print("[5/5] 训练 MLP (hidden=(128, 64))...")
mlp_large = MLPClassifier(
    hidden_layer_sizes=(128, 64), activation='relu',
    solver='adam', max_iter=500, random_state=42,
    early_stopping=True, validation_fraction=0.1,
    n_iter_no_change=10
)
mlp_large.fit(X_train_scaled, y_train)
classifiers['MLP(128,64)'] = mlp_large
clf_names.append('MLP(128,64)')

# ============================================================
# 3. 评估各分类器单独性能
# ============================================================
print("\n" + "=" * 60)
print("评估各分类器单独性能...")
print("=" * 60)

single_accuracies = {}
for name, clf in classifiers.items():
    y_pred = clf.predict(X_test_scaled)
    acc = accuracy_score(y_test, y_pred) * 100
    single_accuracies[name] = acc
    print(f"  {name:20s}: {acc:.2f}%")

# 获取所有分类器的预测概率（用于后续集成）
proba_dict = {}
for name, clf in classifiers.items():
    if hasattr(clf, 'predict_proba'):
        proba_dict[name] = clf.predict_proba(X_test_scaled)
    else:
        # 如果分类器没有 predict_proba，用 one-hot 编码替代
        y_pred = clf.predict(X_test_scaled)
        proba = np.zeros((len(y_test), n_classes))
        proba[np.arange(len(y_test)), y_pred] = 1.0
        proba_dict[name] = proba

# 同时获取训练集上的预测标签（用于 Double Fault 计算）
train_preds = {}
for name, clf in classifiers.items():
    if hasattr(clf, 'predict_proba'):
        train_preds[name] = np.argmax(clf.predict_proba(X_train_scaled), axis=1)
    else:
        train_preds[name] = clf.predict(X_train_scaled)

# ============================================================
# 4. 5 分类器集成 — 简单平均法
# ============================================================
print("\n" + "=" * 60)
print("5 分类器集成 — 简单平均法...")
print("=" * 60)

# 简单平均法: 对概率取平均
proba_avg = np.mean(list(proba_dict.values()), axis=0)
y_pred_avg = np.argmax(proba_avg, axis=1)
acc_avg5 = accuracy_score(y_test, y_pred_avg) * 100
print(f"  简单平均（5 分类器）: {acc_avg5:.2f}%")

# ============================================================
# 5. 5 分类器集成 — 加权平均法（Stacking）
# ============================================================
print("\n" + "=" * 60)
print("5 分类器集成 — Stacking 加权平均法...")
print("=" * 60)

# 在训练集上构建 Stacking 的元特征（使用交叉验证方式避免数据泄露）
from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression as MetaLR

n_splits = 5
skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)

# 为每个基分类器生成 out-of-fold 预测概率（训练集）
meta_features_train = np.zeros((X_train_scaled.shape[0], len(clf_names) * n_classes))
meta_features_test = np.zeros((X_test_scaled.shape[0], len(clf_names) * n_classes))

for clf_idx, (name, clf) in enumerate(classifiers.items()):
    clf_oof_train = np.zeros((X_train_scaled.shape[0], n_classes))
    clf_test_probas = np.zeros((n_splits, X_test_scaled.shape[0], n_classes))
    
    for fold_idx, (tr_idx, val_idx) in enumerate(skf.split(X_train_scaled, y_train)):
        X_tr_fold = X_train_scaled[tr_idx]
        y_tr_fold = y_train[tr_idx]
        X_val_fold = X_train_scaled[val_idx]
        
        # 复制分类器参数重新训练
        if name == 'Logistic Regression':
            fold_clf = LogisticRegression(
                solver='lbfgs', max_iter=2000, C=1.0, random_state=42
            )
        elif name == 'QDF':
            fold_clf = QuadraticDiscriminantAnalysis(reg_param=0.1)
        elif name == 'CART':
            fold_clf = DecisionTreeClassifier(
                max_depth=10, min_samples_split=5,
                min_samples_leaf=2, random_state=42
            )
        elif name == 'MLP(64)':
            fold_clf = MLPClassifier(
                hidden_layer_sizes=(64,), activation='relu',
                solver='adam', max_iter=500, random_state=42,
                early_stopping=True, validation_fraction=0.1,
                n_iter_no_change=10
            )
        elif name == 'MLP(128,64)':
            fold_clf = MLPClassifier(
                hidden_layer_sizes=(128, 64), activation='relu',
                solver='adam', max_iter=500, random_state=42,
                early_stopping=True, validation_fraction=0.1,
                n_iter_no_change=10
            )
        
        fold_clf.fit(X_tr_fold, y_tr_fold)
        
        # OOF 预测
        if hasattr(fold_clf, 'predict_proba'):
            clf_oof_train[val_idx] = fold_clf.predict_proba(X_val_fold)
            clf_test_probas[fold_idx] = fold_clf.predict_proba(X_test_scaled)
        else:
            val_pred = fold_clf.predict(X_val_fold)
            proba_val = np.zeros((len(val_idx), n_classes))
            proba_val[np.arange(len(val_idx)), val_pred] = 1.0
            clf_oof_train[val_idx] = proba_val
            test_pred = fold_clf.predict(X_test_scaled)
            proba_test = np.zeros((X_test_scaled.shape[0], n_classes))
            proba_test[np.arange(X_test_scaled.shape[0]), test_pred] = 1.0
            clf_test_probas[fold_idx] = proba_test
    
    start_idx = clf_idx * n_classes
    end_idx = (clf_idx + 1) * n_classes
    meta_features_train[:, start_idx:end_idx] = clf_oof_train
    # 对测试集取多折平均
    meta_features_test[:, start_idx:end_idx] = np.mean(clf_test_probas, axis=0)

# 训练元学习器（Logistic Regression）
meta_clf = MetaLR(solver='lbfgs', max_iter=2000, random_state=42)
meta_clf.fit(meta_features_train, y_train)
y_pred_stacking5 = meta_clf.predict(meta_features_test)
acc_stacking5 = accuracy_score(y_test, y_pred_stacking5) * 100
print(f"  Stacking 加权（5 分类器）: {acc_stacking5:.2f}%")

# ============================================================
# 6. Double Fault 度量 — 选择互补性最好的 3 个分类器
# ============================================================
print("\n" + "=" * 60)
print("计算 Double Fault 度量矩阵...")
print("=" * 60)

def double_fault(pred1, pred2, y_true):
    """计算两个分类器之间的 Double Fault 度量"""
    # N^{00}: 两个分类器同时分类错误的样本数
    both_wrong = np.sum((pred1 != y_true) & (pred2 != y_true))
    return both_wrong / len(y_true)

# 在训练集上计算 Double Fault 矩阵
n_clf = len(clf_names)
df_matrix = np.zeros((n_clf, n_clf))
for i in range(n_clf):
    for j in range(n_clf):
        if i == j:
            df_matrix[i, j] = 0.0
        else:
            df_matrix[i, j] = double_fault(
                train_preds[clf_names[i]],
                train_preds[clf_names[j]],
                y_train
            )

print("\nDouble Fault 矩阵 (训练集):")
print(f"{'':>18}", end="")
for name in clf_names:
    print(f"{name:>12}", end="")
print()
for i, name in enumerate(clf_names):
    print(f"{name:>18}", end="")
    for j in range(n_clf):
        print(f"{df_matrix[i, j]:12.4f}", end="")
    print()

# 寻找互补性最好的 3 个分类器组合（平均 Double Fault 最小）
best_combo = None
best_avg_df = float('inf')

# 所有 C(5,3)=10 种组合
for combo in combinations(range(n_clf), 3):
    # 计算该组合内各对分类器的平均 Double Fault
    pair_dfs = []
    for i, j in combinations(combo, 2):
        pair_dfs.append(df_matrix[i, j])
    avg_df = np.mean(pair_dfs)
    
    combo_names = [clf_names[k] for k in combo]
    print(f"  组合 {combo_names}: 平均 DF = {avg_df:.4f}")
    
    if avg_df < best_avg_df:
        best_avg_df = avg_df
        best_combo = combo

best_combo_names = [clf_names[k] for k in best_combo]
print(f"\n最优 3 分类器组合: {best_combo_names}")
print(f"平均 Double Fault: {best_avg_df:.4f}")

# ============================================================
# 7. 最优 3 分类器集成 — 简单平均法
# ============================================================
print("\n" + "=" * 60)
print("最优 3 分类器集成 — 简单平均法...")
print("=" * 60)

best3_probas = [proba_dict[clf_names[k]] for k in best_combo]
proba_avg3 = np.mean(best3_probas, axis=0)
y_pred_avg3 = np.argmax(proba_avg3, axis=1)
acc_avg3 = accuracy_score(y_test, y_pred_avg3) * 100
print(f"  简单平均（最优 3 分类器）: {acc_avg3:.2f}%")
print(f"  分类器组合: {best_combo_names}")

# ============================================================
# 8. 最优 3 分类器集成 — Stacking 加权平均法
# ============================================================
print("\n" + "=" * 60)
print("最优 3 分类器集成 — Stacking 加权平均法...")
print("=" * 60)

# 使用之前交叉验证生成的元特征，但仅选取最优 3 个分类器的概率
best3_indices = []
for k in best_combo:
    for c in range(n_classes):
        best3_indices.append(k * n_classes + c)

meta_features_train_best3 = meta_features_train[:, best3_indices]
meta_features_test_best3 = meta_features_test[:, best3_indices]

meta_clf_best3 = MetaLR(solver='lbfgs', max_iter=2000, random_state=42)
meta_clf_best3.fit(meta_features_train_best3, y_train)
y_pred_stacking3 = meta_clf_best3.predict(meta_features_test_best3)
acc_stacking3 = accuracy_score(y_test, y_pred_stacking3) * 100
print(f"  Stacking 加权（最优 3 分类器）: {acc_stacking3:.2f}%")

# ============================================================
# 9. 汇总结果并生成 LaTeX 表格
# ============================================================
print("\n" + "=" * 60)
print("实验汇总")
print("=" * 60)

print(f"\n{'方法':<40} {'准确率 (%)':>12}")
print("-" * 55)
for name, acc in single_accuracies.items():
    print(f"{name:<40} {acc:>12.2f}")
print("-" * 55)
print(f"{'简单平均 (5 分类器)':<40} {acc_avg5:>12.2f}")
print(f"{'Stacking 加权 (5 分类器)':<40} {acc_stacking5:>12.2f}")
print(f"{'简单平均 (最优 3 分类器)':<40} {acc_avg3:>12.2f}")
print(f"{'Stacking 加权 (最优 3 分类器)':<40} {acc_stacking3:>12.2f}")

# ============================================================
# 10. 生成 LaTeX 代码片段
# ============================================================
print("\n" + "=" * 60)
print("LaTeX 表格代码（复制到 ensemble_hw.tex 替换占位符）")
print("=" * 60)

# 单个分类器性能表
print("\n--- 表 2: 单个分类器性能 ---")
print(r"""\begin{table}[H]
\centering
\caption{各基分类器在测试集上的准确率}
\label{tab:single_perf}
\begin{tabular}{lcc}
\toprule
\textbf{分类器} & \textbf{准确率 (\%)} & \textbf{参数} \\
\midrule""")
params = {
    'Logistic Regression': r'$C=1.0$, multinomial',
    'QDF': r'reg\_param=0.1',
    'CART': r'max\_depth=10',
    'MLP(64)': r'hidden=(64,)',
    'MLP(128,64)': r'hidden=(128, 64)',
}
for name in clf_names:
    print(fr"  {name} & {single_accuracies[name]:.2f} & {params[name]} \\")
print(r"""\bottomrule
\end{tabular}
\end{table}""")

# 5 分类器集成表
print("\n--- 表 3: 5 分类器集成 ---")
print(r"""\begin{table}[H]
\centering
\caption{5 个分类器集成性能对比}
\label{tab:ensemble5}
\begin{tabular}{lc}
\toprule
\textbf{集成方法} & \textbf{准确率 (\%)} \\
\midrule""")
print(fr"  简单平均法 & {acc_avg5:.2f} \\")
print(fr"  Stacking 加权平均法 & {acc_stacking5:.2f} \\")
print(fr"  最佳单分类器 ({max(single_accuracies, key=single_accuracies.get)}) & {max(single_accuracies.values()):.2f} \\")
print(r"""\bottomrule
\end{tabular}
\end{table}""")

# Double Fault 矩阵
print("\n--- 表 4: Double Fault 矩阵 ---")
print(r"""\begin{table}[H]
\centering
\caption{Double Fault 度量矩阵（训练集）}
\label{tab:df}
\begin{tabular}{l""", end="")
for _ in range(n_clf):
    print("c", end="")
print(r"""}
\toprule""")
# 表头
header = " & " + " & ".join(clf_names) + r" \\"
print(fr"  {header}")
print(r"  \midrule")
for i, name in enumerate(clf_names):
    row = f"  {name}"
    for j in range(n_clf):
        row += f" & {df_matrix[i, j]:.4f}"
    row += r" \\"
    print(row)
print(r"""\bottomrule
\end{tabular}
\end{table}""")

# 最优 3 分类器集成表
print("\n--- 表 5: 最优 3 分类器集成 ---")
print(r"""\begin{table}[H]
\centering
\caption{基于 Double Fault 度量的最优 3 分类器组合集成性能}
\label{tab:best3}
\begin{tabular}{lcc}
\toprule
\textbf{集成方法} & \textbf{分类器组合} & \textbf{准确率 (\%)} \\
\midrule""")
print(fr"  简单平均法 & {', '.join(best_combo_names)} & {acc_avg3:.2f} \\")
print(fr"  Stacking 加权平均法 & {', '.join(best_combo_names)} & {acc_stacking3:.2f} \\")
print(fr"  简单平均法（5 分类器） & 全部 5 个 & {acc_avg5:.2f} \\")
print(r"""\bottomrule
\end{tabular}
\end{table}""")

# 完整汇总表
print("\n--- 表 6: 完整性能汇总 ---")
print(r"""\begin{table}[H]
\centering
\caption{所有方法的分类准确率汇总}
\label{tab:summary}
\begin{tabular}{lc}
\toprule
\textbf{方法/分类器} & \textbf{准确率 (\%)} \\
\midrule
\multicolumn{2}{c}{\textit{单个分类器}} \\
\midrule""")
for name in clf_names:
    print(fr"  {name} & {single_accuracies[name]:.2f} \\")
print(r"""\midrule
\multicolumn{2}{c}{\textit{5 分类器集成}} \\
\midrule""")
print(fr"  简单平均法 & {acc_avg5:.2f} \\")
print(fr"  Stacking 加权 & {acc_stacking5:.2f} \\")
print(r"""\midrule
\multicolumn{2}{c}{\textit{最优 3 分类器集成 (Double Fault 选择)}} \\
\midrule""")
print(fr"  简单平均法 & {acc_avg3:.2f} \\")
print(fr"  Stacking 加权 & {acc_stacking3:.2f} \\")
print(r"""\bottomrule
\end{tabular}
\end{table}""")

print("\n" + "=" * 60)
print("实验完成！")
print("=" * 60)
