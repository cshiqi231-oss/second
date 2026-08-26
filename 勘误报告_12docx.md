# 勘误报告：实验原始数据 vs 文件12表格对比

> 基准：`大学英语作业/实验原始数据.csv`（45份问卷原始数据）
> 对比对象：`大学英语作业/12.docx`（内嵌5张表格）、`table_desc.tex`、`table_corr.tex`、`table_reg.tex`、`table_med.tex`
> 验证方法：Python脚本 `verify_stats.py` 从CSV重新计算所有统计量，与报告值逐一比对（35项检查，容差±0.005）

---

## 结论：无数据错误

**所有35项统计量检查均通过。** 12.docx 和 .tex 表格中的均值、标准差、相关系数、p值、回归系数、R² 等均与原始数据计算值一致。

---

## 发现的差异（非数据错误，属格式/范围不一致）

### 1. 表格范围不一致（12.docx 是 .tex 的子集）

| 表格 | 12.docx 行数 | .tex 行数 | 缺失 |
|------|-------------|----------|------|
| 描述统计 (Table 1) | 10个变量 | 13个变量 | Participation、Teacher Mobility、Peer Slacking |
| 相关矩阵 (Table 2) | 12对 | 20对 | 8对（见下方） |

**12.docx 缺失的8对相关系数**：
- Influence (Avg) & Distraction Total
- Exam Type & Distraction Total
- Peer Slacking & Distraction Total
- Teacher Mobility & Distraction Total
- N Distract Factors & Distraction Total
- Seat Distance & Hypo Near-Center
- #Distfactors & Seat Composite
- Gender & Distraction Total

> **建议**：如果12.docx用于正式提交，需确认是故意精简还是遗漏。论文全表（.tex）包含全部20对。

### 2. 小数精度不一致

12.docx 统一四舍五入到 **3位小数**，.tex 到 **4位小数**。以下为显著差异：

| 统计量 | 12.docx | .tex / 精确值 | 差异 |
|--------|---------|--------------|------|
| Lateral & Distract Total p | 0.040 | 0.0401 | 少一位精度 |
| Seat Comp & Distract Total p | 0.027 | 0.0269 | 少一位精度 |
| Seat Dist & Influence(Dist) p | 0.026 | 0.0257 | 少一位精度 |
| Seat Comp & Influence(Avg) p | 0.028 | 0.0277 | 少一位精度 |
| Model 2 Adj. R² | 0.063 | 0.0629 | 四舍五入 |
| Model 1 p(F) | 0.117 | 0.1166 | 四舍五入 |
| Model 2 p(F) | 0.357 | 0.3565 | 四舍五入 |

> **建议**：按AGENTS.md规范，所有统计量应报**精确p值**（如 $p = 0.0269$ 而非 $p = 0.027$）。建议统一为4位小数。

### 3. p < 0.001 的标记方式

| 位置 | 12.docx | .tex |
|------|---------|------|
| Duration & Distract Total | `p < 0.001` | `p = 0.0000` |

两种标记方式均可接受，但论文正文规范要求 **"报告精确 p 值"**。实际 $p \approx 0.0000008$，写 $p < 0.001$ 是合理的。

### 4. 回归表 Model 1 的 R² 精度

| 统计量 | 12.docx | 精确值 |
|--------|---------|--------|
| R² | 0.301 | 0.3010 |
| Adj. R² | 0.185 | 0.1845 |

$\text{Adj. }R^2 = 0.1845$ 四舍五入为 $0.185$（正确），但 $0.185$ 与 $0.1845$ 的差异在报告时可能引起疑问。

---

## 已排除的疑点（验证后确认无误）

| 疑点 | 验证结果 |
|------|---------|
| Seat Distance M=2.17, SD=0.68（n=40，排除"无偏好"） | ✓ 正确 |
| Lateral Position M=2.17, SD=0.83（n=41） | ✓ 正确 |
| r(40) = +0.322, p=0.0401 | ✓ 正确 |
| r(43) = +0.330, p=0.0269 | ✓ 正确 |
| r(38) = -0.352, p=0.0257 | ✓ 正确 |
| 回归 n=15（listwise deletion） | ✓ 正确。排除"无偏好"+缺失值后恰好15人 |
| Model 3 Adj. R² = -0.117 | ✓ 正确（过拟合，9预测变量 vs 15样本） |
| F(2,12)=2.58 | ✓ 正确 |
| 中介效应CI均包含0 | ✓ 正确（无显著中介效应） |

---

## 建议修正项

| 编号 | 位置 | 当前值（12.docx） | 建议值 | 理由 |
|------|------|------------------|--------|------|
| 1 | Table 1 | 10个变量 | 补齐13个变量 | 与论文一致 |
| 2 | Table 2 | 12对相关系数 | 补齐20对 | 与论文一致 |
| 3 | Table 2 所有p值 | 3位小数（如0.040） | 4位小数（如0.0401） | 与规范一致 |
| 4 | Table 3 Model 2 Adj. R² | 0.063 | 0.063（可接受）或0.0629 | 四舍五入合规 |
