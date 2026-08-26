#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
头脑风暴 / Mind Map 生成工具
==============================
支持从 Markdown/Mermaid 语法生成：
  - 终端文本导图 (termaid)
  - SVG 矢量图 (graphviz)
  - PNG 位图 (graphviz)
  - TXT 文本文件

用法:
  python mindmap_brainstorm.py                      # 使用内置示例
  python mindmap_brainstorm.py -f my_ideas.md       # 从文件读取
  python mindmap_brainstorm.py -t "创业点子"          # 快速单主题
  echo "mindmap\n  A\n    B\n  C" | python mindmap_brainstorm.py --stdin

依赖: termaid, graphviz (Python包) + Graphviz 系统二进制 (dot)
"""

import argparse
import os
import sys
import subprocess
from pathlib import Path

WORKSPACE = Path(__file__).parent
OUTPUT_DIR = WORKSPACE / "brainstorm_outputs"

# ---- 内置示例 ----
SAMPLE_MINDMAP = """mindmap
  智能家具插座 - 头脑风暴
    产品功能
      USB-C 快充模块
      无线充电板 (Qi2)
      智能APP远程控制
      过载保护 & 儿童安全锁
      隐藏式走线设计
    目标市场
      家庭用户 (有孩/新房)
      办公家具定制
      酒店/公寓精装配套
      智能家居生态伙伴
    竞争分析
      传统插座厂商 (公牛/小米)
      差异化: 家具一体化 vs 独立配件
      壁垒: 工业设计+专利+家具渠道
    商业模式
      收入: 硬件销售 + OEM/ODM + SaaS(APP)
      成本: 研发(模具/PCB) + 生产 + 渠道
      定价: 中高端 (¥299-¥999/模块)
    行动计划
      阶段一: 原型开发 & 专利申请
      阶段二: 小批量试产 & 家具品牌合作
      阶段三: 电商上线 & A轮融资
"""


def render_termaid(md_source: str, output_file: str | None = None) -> str:
    """使用 termaid 渲染 Mermaid mindmap 语法为终端文本图."""
    from termaid import render

    result = render(md_source)
    if output_file:
        output_file = Path(output_file)
        output_file.write_text(result, encoding="utf-8")
        print(f"[termaid] 文本导图已保存: {output_file}")
    return result


def render_graphviz(md_source: str, fmt: str = "svg", output_name: str = "mindmap") -> str:
    """解析 Mermaid mindmap 语法并用 graphviz 渲染."""
    import graphviz

    lines = [l for l in md_source.strip().split("\n") if l.strip()]
    root = lines[0].replace("mindmap", "").strip() or "头脑风暴"

    # 简单缩进解析 -> 父子关系
    nodes = []
    edges = []
    node_stack = []

    for line in lines[1:]:
        stripped = line.strip()
        if not stripped:
            continue
        indent = len(line) - len(line.lstrip())
        level = indent // 2

        while len(node_stack) > level:
            node_stack.pop()

        node_id = f"n{len(nodes)}"
        label = stripped

        # 检测子分类 (带缩进偏移标记)
        if stripped.startswith("╭") or stripped.startswith("├") or stripped.startswith("╰"):
            continue

        nodes.append((node_id, label))

        if node_stack:
            edges.append((node_stack[-1][0], node_id))

        # 推入栈
        while len(node_stack) <= level:
            node_stack.append(None)
        node_stack[level] = (node_id, label)

    # ---- 构建 Graphviz 图 ----
    dot = graphviz.Digraph(
        "mindmap",
        format=fmt,
        encoding="utf-8",
    )
    dot.attr(
        rankdir="LR",
        splines="polyline",
        bgcolor="#FAFAFA",
        pad="0.5",
        nodesep="0.4",
        ranksep="0.6",
        fontname="Microsoft YaHei",
    )
    dot.attr("node", shape="box", style="filled,rounded", fontname="Microsoft YaHei", fontsize="11")
    dot.attr("edge", color="#888888", arrowsize="0.7")

    # 颜色方案
    COLORS = ["#4A90D9", "#E8F0FE", "#FFF3CD", "#D4EDDA", "#F8D7DA", "#E2D9F3", "#CCE5FF"]

    for i, (nid, label) in enumerate(nodes):
        depth = 0  # simplified
        c = COLORS[min(depth, len(COLORS) - 1)]
        fontcolor = "white" if depth == 0 else "#333333"
        dot.node(nid, label, fillcolor=c, fontcolor=fontcolor)

    for parent, child in edges:
        dot.edge(parent, child)

    out = OUTPUT_DIR / output_name
    out.parent.mkdir(exist_ok=True)
    result = dot.render(str(out), cleanup=True)
    print(f"[graphviz] {fmt.upper()} 导图已保存: {result}")
    return result


def mindmap_from_text(topic: str, subtopics: list[str] | None = None) -> str:
    """从单个主题 + 子主题列表快速生成 Mermaid mindmap 文本."""
    lines = ["mindmap", f"  {topic}"]
    if subtopics:
        for sub in subtopics:
            lines.append(f"    {sub}")
    else:
        # 默认扩展
        for cat in ["定义", "原因", "影响", "解决方案", "案例"]:
            lines.append(f"    {cat}")
    return "\n".join(lines)


# ---- CLI ----
def main():
    parser = argparse.ArgumentParser(description="头脑风暴 / Mind Map 生成工具")
    parser.add_argument("-f", "--file", help="Mermaid mindmap 源文件 (.md / .txt)")
    parser.add_argument("-t", "--topic", help="快速生成单主题导图")
    parser.add_argument("--subtopics", nargs="*", help="子主题列表（配合 -t 使用）")
    parser.add_argument("--stdin", action="store_true", help="从标准输入读取")
    parser.add_argument(
        "-o", "--output", default="mindmap", help="输出文件名前缀 (默认: mindmap)"
    )
    parser.add_argument(
        "--format",
        choices=["svg", "png", "pdf", "txt", "all"],
        default="all",
        help="输出格式 (默认: all = svg + txt)",
    )
    parser.add_argument("--no-terminal", action="store_true", help="不打印到终端")

    args = parser.parse_args()

    # 获取 Mermaid 源
    md_source = None
    if args.stdin:
        md_source = sys.stdin.read()
    elif args.file:
        md_source = Path(args.file).read_text(encoding="utf-8")
    elif args.topic:
        md_source = mindmap_from_text(args.topic, args.subtopics)
    else:
        md_source = SAMPLE_MINDMAP
        print("使用内置示例。提示: -t '主题' 快速生成, -f file.md 从文件读取\n")

    if not md_source:
        print("错误: 无输入内容")
        sys.exit(1)

    # 渲染
    OUTPUT_DIR.mkdir(exist_ok=True)

    # 终端显示
    if not args.no_terminal:
        render_termaid(md_source)

    # 文件输出
    if args.format in ("txt", "all"):
        render_termaid(md_source, OUTPUT_DIR / f"{args.output}.txt")

    if args.format in ("svg", "all"):
        render_graphviz(md_source, "svg", args.output)

    if args.format == "png":
        render_graphviz(md_source, "png", args.output)

    if args.format == "pdf":
        render_graphviz(md_source, "pdf", args.output)

    print(f"\n[DONE] 所有输出保存在: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
