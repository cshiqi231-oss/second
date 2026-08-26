# -*- coding: utf-8 -*-
"""
模式识别与机器学习 — 无监督学习作业 Q9 & Q11
=============================================
Q9: PCA 计算 — 协方差特征分解法 vs SVD 法
Q11: Olivetti Faces 数据集 KNN + PCA 降维实验

环境要求: Python 3.x, numpy, scikit-learn, matplotlib (可选)
"""

import numpy as np
import time
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# Q9: PCA — 协方差特征向量法 vs SVD 法
# ============================================================
print("=" * 60)
print("Q9: 主成分分析 (PCA) — 两种方法对比")
print("=" * 60)

# 原始数据矩阵 X: 5 个样本, 2 个特征
# 每行一个样本: (变量X1, 变量X2)
X_raw = np.array([
    [10, 9],    # 样本 a
    [2,  3],    # 样本 b
    [1,  2],    # 样本 c
    [7,  6.5],  # 样本 d
    [3,  2.5],  # 样本 e
], dtype=np.float64)

print("\n原始数据矩阵 X (5样本 × 2特征):")
print(X_raw)

# ---------- 数据中心化 ----------
# 计算每列均值，减去均值得到中心化数据
mean_vec = np.mean(X_raw, axis=0)
X_centered = X_raw - mean_vec

print(f"\n均值向量: {mean_vec}")
print("中心化后的数据 X_centered:")
print(X_centered)

# ============================================================
# 方法一: 协方差矩阵 → 特征分解 → PCA
# ============================================================
print("\n--- 方法一: 协方差矩阵特征分解法 ---")

n = X_centered.shape[0]  # 样本数
# 协方差矩阵 C = (1/(n-1)) * X^T X  (使用 n-1 作为无偏估计)
# 或 C = (1/n) * X^T X (使用 n 作为 MLE)
# 这里使用 n-1 (样本协方差)
C = np.cov(X_centered.T, bias=False)  # 等价于 (1/(n-1)) * X_centered.T @ X_centered
# 也可以用: C = (X_centered.T @ X_centered) / (n - 1)
print(f"\n协方差矩阵 C (使用 n-1={n-1}):")
print(C)

# 特征分解
eigenvalues, eigenvectors = np.linalg.eigh(C)
# eigh 返回升序排列, 我们按降序重排
idx = np.argsort(eigenvalues)[::-1]  # 降序索引
eigenvalues = eigenvalues[idx]
eigenvectors = eigenvectors[:, idx]

print(f"\n特征值 (降序): {eigenvalues}")
print(f"特征向量 (每列为一个特征向量):")
print(eigenvectors)
print(f"第一主成分方向: {eigenvectors[:, 0]}")
print(f"第二主成分方向: {eigenvectors[:, 1]}")

# 计算主成分得分: Z = X_centered @ W (W 为特征向量矩阵)
Z_cov = X_centered @ eigenvectors
print(f"\n新坐标系下的数据坐标 (协方差法):")
print(Z_cov)

# 贡献率
total_var = np.sum(eigenvalues)
print(f"\n方差贡献率:")
for i, ev in enumerate(eigenvalues):
    print(f"  主成分{i+1}: 特征值={ev:.4f}, 贡献率={ev/total_var*100:.2f}%")

# ============================================================
# 方法二: SVD 分解 → V 矩阵 → PCA
# ============================================================
print("\n--- 方法二: SVD 分解法 ---")

# 对中心化数据矩阵 X_centered 进行 SVD 分解
# X_centered = U @ S @ V^T
# 其中 V 的列是 X_centered^T @ X_centered 的特征向量
U, S, Vt = np.linalg.svd(X_centered, full_matrices=False)
V = Vt.T  # V 的列是右奇异向量

print(f"\n奇异值 S: {S}")
print(f"右奇异向量矩阵 V (每列为一个右奇异向量):")
print(V)

# 主成分得分: Z = X_centered @ V  或 Z = U @ diag(S)
Z_svd = X_centered @ V
# 等价于: Z_svd2 = U @ np.diag(S)
print(f"\n新坐标系下的数据坐标 (SVD法):")
print(Z_svd)

# ============================================================
# 对比两种方法
# ============================================================
print("\n--- 对比两种方法的结果 ---")
print(f"\n协方差法 Z:\n{Z_cov}")
print(f"\nSVD法 Z:\n{Z_svd}")

# 检查符号差异: PCA 中特征向量方向可以取反, 不影响结果
# 检查是否仅符号不同
diff = np.abs(np.abs(Z_cov) - np.abs(Z_svd))
is_same = np.allclose(diff, 0, atol=1e-10)
print(f"\n两种方法结果是否一致 (允许符号差异): {is_same}")

# 详细对比
print("\n逐样本对比 (协方差法 vs SVD法):")
for i in range(len(X_raw)):
    print(f"  样本{i+1}: 协方差法={Z_cov[i]}, SVD法={Z_svd[i]}")

# 特征向量对比
print(f"\n协方差法特征向量:\n{eigenvectors}")
print(f"\nSVD法 V 矩阵:\n{V}")
# 检查是否仅符号不同
evec_diff = np.abs(np.abs(eigenvectors) - np.abs(V))
evec_same = np.allclose(evec_diff, 0, atol=1e-10)
print(f"特征向量是否一致 (允许符号差异): {evec_same}")

# 使用 sklearn 验证
from sklearn.decomposition import PCA
pca = PCA(n_components=2)
Z_sklearn = pca.fit_transform(X_raw)
print(f"\nsklearn PCA 结果:\n{Z_sklearn}")
print(f"sklearn 特征向量:\n{pca.components_.T}")
print(f"sklearn 解释方差比: {pca.explained_variance_ratio_}")

print("\n" + "=" * 60)

# ============================================================
# Q11: Olivetti Faces KNN + PCA 实验
# ============================================================
print("Q11: Olivetti Faces 数据集 KNN + PCA 降维实验")
print("=" * 60)

from sklearn.datasets import fetch_olivetti_faces
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score
from sklearn.decomposition import PCA as PCA_sklearn
from sklearn.preprocessing import StandardScaler

# ---------- 加载数据 ----------
print("\n加载 Olivetti Faces 数据集...")
faces = fetch_olivetti_faces(shuffle=True, random_state=42)
X, y = faces.data, faces.target

print(f"数据集大小: {X.shape[0]} 样本")
print(f"特征维度: {X.shape[1]} (64×64 灰度图)")
print(f"类别数: {len(np.unique(y))} (每人一类)")
print(f"每类样本数: {np.bincount(y)}")

# ---------- 划分训练集和测试集 (80/20) ----------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"\n训练集: {X_train.shape[0]} 样本")
print(f"测试集: {X_test.shape[0]} 样本")

# ---------- 实验 (1): 原始 4096 维 + KNN ----------
print("\n--- 实验 (1): 原始 4096 维 + KNN (k=3) ---")

knn = KNeighborsClassifier(n_neighbors=3, weights='distance')

# 训练
train_start = time.time()
knn.fit(X_train, y_train)
train_time = time.time() - train_start

# 预测 + 计时
pred_start = time.time()
y_pred = knn.predict(X_test)
pred_time = time.time() - pred_start

acc = accuracy_score(y_test, y_pred)
print(f"  准确率: {acc*100:.2f}%")
print(f"  训练耗时: {train_time*1000:.2f} ms")
print(f"  预测耗时: {pred_time*1000:.2f} ms")
print(f"  预测总耗时: {pred_time*1000:.2f} ms (按要求不统计训练耗时)")

# ---------- 实验 (2): PCA 降维 + KNN ----------
print("\n--- 实验 (2): PCA 降维 + KNN ---")

# 测试不同的保留成分数 k
k_values = list(range(1, 11)) + [15, 20, 30, 50, 100, 200, 300]

results = []
for k in k_values:
    # PCA 降维
    pca = PCA_sklearn(n_components=k, random_state=42)
    
    # 在训练集上拟合 PCA, 然后转换训练集和测试集
    train_start = time.time()
    X_train_pca = pca.fit_transform(X_train)
    X_test_pca = pca.transform(X_test)
    pca_time = time.time() - train_start
    
    # KNN 训练
    knn = KNeighborsClassifier(n_neighbors=3, weights='distance')
    knn.fit(X_train_pca, y_train)
    
    # KNN 预测 + 计时
    pred_start = time.time()
    y_pred_pca = knn.predict(X_test_pca)
    pred_time_pca = time.time() - pred_start
    
    acc_pca = accuracy_score(y_test, y_pred_pca)
    explained_var = np.sum(pca.explained_variance_ratio_) * 100
    
    results.append({
        'k': k,
        'accuracy': acc_pca * 100,
        'pred_time_ms': pred_time_pca * 1000,
        'explained_var': explained_var
    })
    
    print(f"  k={k:3d}: 准确率={acc_pca*100:.2f}%, "
          f"解释方差={explained_var:.1f}%, "
          f"预测耗时={pred_time_pca*1000:.2f} ms")

# ---------- 汇总表格 ----------
print("\n" + "=" * 60)
print("实验结果汇总")
print("=" * 60)
print(f"\n{'k (主成分数)':<15} {'准确率 (%)':<15} {'解释方差 (%)':<15} {'预测耗时 (ms)':<15}")
print("-" * 60)
print(f"{'4096 (原始)':<15} {acc*100:<15.2f} {'100.00':<15} {pred_time*1000:<15.2f}")
for r in results:
    print(f"{r['k']:<15} {r['accuracy']:<15.2f} {r['explained_var']:<15.1f} {r['pred_time_ms']:<15.2f}")

# ---------- 寻找最佳 k ----------
best = max(results, key=lambda r: r['accuracy'])
print(f"\n最佳 k = {best['k']}, 准确率 = {best['accuracy']:.2f}%, 预测耗时 = {best['pred_time_ms']:.2f} ms")

# 与原始维度对比
print(f"\n原始 4096 维: 准确率 = {acc*100:.2f}%, 预测耗时 = {pred_time*1000:.2f} ms")
print(f"最佳 PCA ({best['k']}维): 准确率 = {best['accuracy']:.2f}%, 预测耗时 = {best['pred_time_ms']:.2f} ms")
print(f"准确率变化: {best['accuracy'] - acc*100:+.2f}%")
print(f"预测速度提升: {pred_time*1000 / best['pred_time_ms']:.1f}x")

print("\n完成!")
