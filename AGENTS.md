# AGENTS.md — 工作区配置

## 项目结构

| 目录 | 内容 | 状态 |
|------|------|------|
| `模式识别与机器学习/` | PRML 课程：讲义(1-5章)、复习文档、决策树/集成学习/无监督学习作业 | ✅ 复习PDF已编译；决策树作业已提交；无监督学习作业已编译(13页, `unsupervised_hw.pdf`) |
| `创新创业/` | 创业课程：讲义、商业计划书(智能家具插座)、路演PPT | ✅ 已完成 |
| `毛中特期末论文_毛泽东思想活的灵魂.md` | 毛中特课程：期末论文（选题2：毛泽东思想活的灵魂的内容及启示） | ✅ 已完成，~3100字 |
| `《毛中特》期末试题.docx` | 毛中特课程：期末试题要求（根目录） | 只读；提取需用 `python-docx` + UTF-8 |
| `大学英语作业/` | 英语四：课堂座位与注意力调查（45份问卷 → 统计分析报告） | ✅ 已完成 |
| `口述史/` | 私史课：采访录音转录 → 口述史论文 | ✅ 已完成 |
| `数据结构/` | 习题 + 复习资料 + 期末练习 + **课程设计_推箱子/** | 讲义在根目录；推箱子课程设计详见下方 |
| `原子物理/` | 第1-8章讲义 + 复习文档 | ✅ 复习PDF已编译 |
| `数字电路/` | 数字电路课程：授课PPT/PDF(1-8章)+习题课PDF → 复习资料(.md/.tex/.pdf)；实验报告；`extracted_text/`提取文本 | ✅ 复习PDF已编译(5页)；已逐章校对（零事实性错误）；Ch5触发器=★★★核心 |
| `人工智能原理/` | AI原理课程：授课PPT(2-15章)+习题课PPT → 复习资料(.md/.tex/.pdf)；第十二章作业；制作过程文档 | ✅ 复习PDF已编译(7页)；Ch7-12=★★★；不考Ch15 |
| `自动控制原理/` | 自控原理课程：讲义PDF(2-8章)+课程梳理PPT+考试音频 → 复习资料(.md/.tex/.pdf)；Ch2/3/4/5/6/7=★★★核心计算 | ✅ 复习PDF已编译(9页)；音频已转录；基于教师音频标注考试重点 |
| `串流测试/` | LAN 文件实时同步系统：WebSocket + watchdog + Web UI | ✅ 可用；`sync_server.py` 启动后访问 `http://{IP}:9876` |
| `我的/` | 健身计划、日程安排 | — |
| `.sisyphus/plans/` | 周日程管理 | — |
| `.opencode/skills/` | OpenCode Skill 文件（`lan-sync.md` = LAN 同步技能） | — |

根目录工具脚本：`ai_brainstorm.py`（DeepSeek头脑风暴）、`mindmap_brainstorm.py`（思维导图）、`transcribe_speakers.py`（语音转录+说话人分离）、`extract_pptx.py`（PPTX文本提取工具）、`extract_digital_pdfs.py`（PDF文本提取工具）、`verify_stats.py`（统计验证工具）。

---

## 环境

### 关键路径
- **Python**: `E:\anaconda\python.exe` (3.13)
- **xelatex**: `C:\Users\92952\AppData\Local\Programs\MiKTeX\miktex\bin\x64\xelatex.exe`
- **pdflatex**: 同上目录
- **pdftotext**: 同上目录
- **Graphviz dot**: `C:\Program Files\Graphviz\bin\dot.exe`

### 编码
- 所有 `.tex` 文件 → **UTF-8**
- Python 脚本有 emoji/特殊字符 → 先设 `$env:PYTHONIOENCODING = 'utf-8'`

### 已安装的关键库
`faster-whisper`, `pyannote.audio` (HF_TOKEN已配置), `python-pptx`, `python-docx`, `pdf2docx`, `docx2pdf`, `pywin32`, `demucs`, `basic-pitch`, `librosa`, `scipy`, `pandas`, `statsmodels`, `scikit-learn`, `openai`, `termaid`, `graphviz`

---

## 关键约定

### LaTeX
- **中文必须用 `xelatex` + `ctex` 文档类**。`pdflatex` 不支持中文。
- 编译后清理 `.aux`, `.log`, `.out` 等临时文件。
- 源 PDF 讲义只读，不修改。

### PowerShell 5.1 注意
- 不支持 `&&` 链式，用 `; if ($?) { }` 替代。
- 含空格路径必须引号：`& "C:\path with spaces\tool.exe"`。
- `New-Item` 对中文路径优先用 `-Path`（`-LiteralPath` 偶有参数绑定错误）。

### Python 环境
- Anaconda 环境，使用 `python` 命令即可（`E:\anaconda\python.exe` 在 PATH 中）。
- DeepSeek API Key 已配置在环境变量 `DEEPSEEK_API_KEY`。

---

## 常见陷阱

- **问卷星 CSV**：有 BOM 头，用 `encoding='utf-8-sig'` 读取；多选列每列独立，选中填标签、未选中为空串，需转 0/1。
- **`.doc` 文件转换**：必须通过 Word COM (`pywin32`) 且用**绝对路径**；Word 可能弹对话框，设 `word.DisplayAlerts = 0`。
- **`.docx` 中文提取**：`python-docx` 在 PowerShell 下输出中文可能乱码，需 `sys.stdout.reconfigure(encoding='utf-8')` 或用 `print()` 直接输出。`《毛中特》期末试题.docx` 即为例。
- **python-pptx `add_picture()`**：必须**绝对路径**，不支持相对路径。
- **faster-whisper 转录**：48kHz 音频需先 `scipy.signal.resample` 到 16kHz，否则 VAD 异常。
- **PyMuPDF > pdftotext**：提取中文 PDF 文本时，PyMuPDF 效果优于 pdftotext。
- **faster-whisper 转录**：48kHz 音频需先 `scipy.signal.resample` 到 16kHz，否则 VAD 异常。
- **PowerShell `Select-String`**：中文路径输出可能乱码，Core（pwsh.exe）正常；脚本内用 `[Console]::OutputEncoding = [Text.Encoding]::UTF8` 缓解。

---

## 数字电路 — 复习资料校对须知

> 复习资料位于 `数字电路/`，`数字电路_期末复习.md|.tex|.pdf` 为正式复习文件。

### 校对流程
1. **文本提取**：根目录 `extract_digital_pdfs.py`（PyMuPDF+python-pptx）→ `extracted_text/*.txt`
2. **交叉验证**：复习资料 `.md` 逐条对照 `extracted_text/` 中的原始讲义文本和习题课文本
3. **公式验证**：所有特性方程、功能表、例题必须代入验证（不依赖记忆）

### 已知陷阱
- **Ch5 是核心**（单独配24页习题课），四种触发器功能表/特性方程/波形画法必须正确
- **不考具体芯片内部结构**：Ch3 只讲外特性（TTL vs CMOS 对比），不讲内部电路
- **卡诺图行列按格雷码顺序**（00,01,11,10），不是二进制顺序
- **教材记号**：对偶函数用 $F^*$（部分教材用 $F'$），反函数用 $\bar{F}$
- **TeX 编译**：xelatex 两遍，零报错；`\usepackage{hyperref}` 为正确拼写

---

## 模式识别与机器学习 — 作业编写规范

### LaTeX 模板
- 使用 `\documentclass[UTF8,a4paper,12pt]{ctexart}`（中文必须 xelatex）
- 固定导入包序列：`geometry`(margin 2.5cm) → `amsmath,amssymb,amsthm,mathtools` → `booktabs,tabularx,array,multirow,makecell` → `graphicx,tikz,float` → `xcolor,tcolorbox` → `hyperref` → `enumitem` → `fancyhdr` → `listings`
- 参考模板：`决策树作业.tex`、`模式识别作业-集成学习.tex`
- 中文字体：`SimSun`(宋体) / `SimHei`(黑体) / `KaiTi`(楷体)，通过 `\setCJKmainfont{SimSun}[BoldFont=SimHei, ItalicFont=KaiTi]` 设置
- 编译：xelatex 两遍（解决交叉引用），编译后清理 `.aux`, `.log`, `.out`

### Python 实验代码
- 文件命名：`*_experiment.py`（如 `ensemble_experiment.py`、`unsupervised_hw_experiment.py`）
- 编码声明：`# -*- coding: utf-8 -*-`
- 必须包含：环境说明、算法步骤注释、结果打印
- 运行前设 `$env:PYTHONIOENCODING = 'utf-8'` 避免中文乱码

### PDF 数据提取陷阱
- 部分 PDF 中的表格以**图像**形式嵌入，pdftotext 和 PyMuPDF 的 `find_tables()` 均无法提取
- 应对策略：OCR.space API (免费，`apikey='helloworld'`) 或 PyMuPDF `get_pixmap()` 高 DPI 渲染后 OCR
- `pdftotext -enc UTF-8 -layout` 对中文 PDF 效果最好（比 PyMuPDF `get_text()` 强）

---

## 工作约定

1. 源讲义 PDF 只读，不修改、不移动。
2. LaTeX: 先写出完整 `.tex`，确认后再编译。
3. 编译后清理临时文件（`.aux`, `.log`, `.out`）。
   - **xelatex 编译可能超60s**（中文+ctex），工具默认 timeout=120s 为宜。
4. 工作区有写入权限（NTFS: Authenticated Users/Users 有 Modify 权限）。
5. **生成文件需同步到 `串流测试/`**：任何新建或修改的工作文件（`.md`、`.tex`、`.pdf`、`.py` 等），在保存后应将其副本复制到 `串流测试/` 目录中，以便 LAN 同步到其他设备。

---

## 模式识别与机器学习 — 复习资料

> 复习资料位于 `模式识别与机器学习/`。以下为已生成的正式复习文件：

| 文件 | 页数 | 说明 |
|------|------|------|
| `prml_comprehensive_review.pdf` | 27 页 | **总复习资料**：第2–12章，整合课件+录音重点+作业题型（序章不考） |
| `prml_review_advice.pdf` | 11 页 | **复习建议**：基于复习课录音的逐章考点分析 |
| `conference_guide.pdf` | 11 页 | **会议投稿指南**：ECCV/NeurIPS/ICML/ICLR/ACM MM 五大会投稿攻略 |
| `review.pdf` | — | 原有复习文档（仅 Ch1–6 详细，Ch7–12 缺失） |
| `transcript_prml.txt` | 1413 段 | 56 分钟复习课录音完整转录 |

### 录音转录注意事项
- **m4a 格式**：soundfile / librosa 无法直接读取 m4a。使用 `av` 库或 faster-whisper 内建解码器。
- **48kHz → 16kHz 重采样**：faster-whisper 的 VAD 在 48kHz 下异常（0 段输出），必须用 `scipy.signal.resample` 先降至 16kHz。
- **大文件分片续传**：56min 音频使用 medium 模型会超时。策略：前半段用 medium 模型直接从文件转写，后半段用 `av` 解码后 numpy 切片 + small 模型继续。
- **考试重点标注**：录音中助教逐章划重点，★★★=明确标注重考点，不考内容也明确排除（如流形学习、层次聚类、核函数计算）。

### 会议论文模板
- 已下载至 `会议模板/`（77 个文件，约 15MB）：NeurIPS、ICML、ICLR、CVPR/ECCV、ACM 五套官方 LaTeX 模板。
- Overleaf 替代方案：各会议在 Overleaf 均有官方模板（搜索会议名即可）。

---

## 大学英语作业 — 论文格式规范

> 详细规范见 `大学英语作业/论文写作注意事项.md`。以下为 AI 最易出错的核心规则：

### 统计量格式（严禁简化）

| 统计量 | 正确（必须） | 错误（禁止） |
|--------|-------------|-------------|
| 相关系数 | `r(43) = 0.330, p = 0.027` | `r=0.330, p<0.05`（缺自由度） |
| R² | `R² = 0.301, F(2, 12) = 2.58, p = 0.117` | `R^2=0.301`（符号错） |
| 均值 | `M = 4.00, SD = 1.00` | `mean=4, std=1` |
| 总/子样本 | `N = 45` / `n = 15` | 大小写 n 混用 |

**核心规则**：
- 所有统计量小数点前必须保留 0（`p = 0.027` 不是 `p = .027`）
- 报告精确 p 值（如 `0.117`），不要写 `p > 0.05`。标注 `*p < 0.05` `**p < 0.01` `***p < 0.001`
- 编译：必须 `xelatex`（中文），跑两遍；`\input{}` 的表文件必须和主文件同目录

---

## 数据结构 — 课程设计_推箱子 (Sokoban)

> 位于 `数据结构/课程设计_推箱子/`，已同步到 `串流测试/课程设计_推箱子/`

### 项目结构

| 文件 | 说明 |
|------|------|
| `sokoban.py` | 核心游戏引擎 — 状态表示、移动规则、胜负判定 |
| `levels.py` | 关卡数据 — XSB 解析器、box_it(6关) + zodiac(4关) |
| `solver.py` | 自动求解器 — BFS + A* 搜索、死锁检测、启发式函数 |
| `gui.py` | Pygame 图形界面 — 渲染、键盘控制、自动演示 |
| `main.py` | 主程序入口 — CLI 命令行、批量求解 |
| `report.tex` / `report.pdf` | 课程设计报告 (9页) |

### 用法

```powershell
cd 数据结构\课程设计_推箱子
$env:PYTHONIOENCODING='utf-8'

# 批量求解所有关卡
python main.py

# 图形界面 (关卡编号 0-9)
python main.py --gui 1

# 自动演示求解过程
python main.py --demo 2

# 仅求解并显示答案
python main.py --level 2 --solutions
```

### 关键设计决策

- **状态表示**: 不可变元组 `(player_pos, frozenset(box_positions))` — 可哈希，用于 BFS/A* 去重
- **XSB 解析**: 空格→`-` (floor)，`_`→`-`，短行右补齐
- **死锁检测**: 角落死锁 + 保守边缘死锁，防止过度剪枝
- **关卡数据**: box_it 为自验证数据，zodiac 四关来自 USokoban 官方发行版 (60/39/75/32 箱，极度复杂)

### 已知限制

- A* 求解器仅适用于 2–3 箱的简单关卡
- zodiac 十二生肖关卡 (32–75 箱) 为专业级谜题，无法自动求解
- Pygame 依赖需提前安装: `pip install pygame`
