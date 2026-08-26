#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AI 头脑风暴助手 / AI Brainstorming Assistant
=============================================
基于 DeepSeek API 的交互式多层次头脑风暴工具。
通过逐轮追问，层层深入话题，最终合成结构化思维导图。

特性：
  - 多轮递进式问询（可配置深度 1-5 轮）
  - 6 种思维框架：通用探索、SWOT、PEST、波特五力、STP、自由发散
  - 自动合成 Mermaid 思维导图格式
  - 可结合 mindmap_brainstorm.py 渲染 SVG

用法:
  python ai_brainstorm.py                          # 交互模式
  python ai_brainstorm.py -t "创业项目头脑风暴"      # 快速指定主题
  python ai_brainstorm.py --depth 3                # 3 轮追问（默认）
  python ai_brainstorm.py --mode swot               # 使用 SWOT 框架

依赖: openai, termaid (可选，用于终端导图)
环境变量: DEEPSEEK_API_KEY
"""

import argparse
import json
import os
import sys
import textwrap
from datetime import datetime
from pathlib import Path

# ---- 配置 ----
WORKSPACE = Path(__file__).parent
OUTPUT_DIR = WORKSPACE / "brainstorm_outputs"
SESSION_DIR = WORKSPACE / "brainstorm_sessions"

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-v4-flash"  # 成本最低

FRAMEWORKS = {
    "general": {
        "name": "通用探索",
        "description": "从多维度自由探索主题",
        "first_round_prompt": "针对这个主题，请生成5-7个关键的探索性问题，覆盖定义、原因、影响、解决方案、案例等维度。每个问题单独一行，以 '- ' 开头。",
        "deepen_prompt": "根据用户上一轮的完整回答，提炼出尚未充分探索的方面，生成3-5个更深层的追问。要求：1) 每次追问应比上一轮更具体、更有深度；2) 不要重复已问过的问题；3) 关注用户回答中暴露的薄弱环节。每个问题单独一行，以 '- ' 开头。",
        "synthesize_prompt": "根据以下多轮问答的完整记录，生成一个结构化的思维导图。要求：\n1. 使用 Mermaid mindmap 语法\n2. 以原始主题为根节点\n3. 至少3层深度\n4. 中文输出\n5. 每个节点简洁（10字以内）\n\n仅输出 mindmap 代码块的内容。",
    },
    "swot": {
        "name": "SWOT 分析",
        "description": "优势(S)、劣势(W)、机会(O)、威胁(T) 四维分析",
        "first_round_prompt": "针对这个主题，请生成4组问题，分别对应SWOT框架的四个维度：\n- S-Strengths 优势（2个问题）\n- W-Weaknesses 劣势（2个问题）\n- O-Opportunities 机会（2个问题）\n- T-Threats 威胁（2个问题）\n每个问题单独一行，以 '- ' 开头。",
        "deepen_prompt": "基于用户对SWOT四个维度的回答，对每个维度提出1-2个深层次的追问，帮助用户挖掘更本质的洞察。每个问题单独一行，以 '- ' 开头。",
        "synthesize_prompt": "根据以下多轮SWOT分析问答记录，生成一个结构化的思维导图。要求：\n1. 使用 Mermaid mindmap 语法\n2. 以原始主题为根节点，SWOT为一级分支\n3. 至少3层深度\n4. 中文输出\n5. 每个节点简洁（10字以内）\n\n仅输出 mindmap 代码块的内容。",
    },
    "pest": {
        "name": "PEST 分析",
        "description": "政治(P)、经济(E)、社会(S)、技术(T) 宏观环境分析",
        "first_round_prompt": "针对这个主题，请生成PEST框架的4组问题：\n- P-政治/政策（2个问题）\n- E-经济/市场（2个问题）\n- S-社会/文化（2个问题）\n- T-技术/创新（2个问题）\n每个问题单独一行，以 '- ' 开头。",
        "deepen_prompt": "基于用户对PEST四个维度的回答，对每个维度提出1-2个深层次追问。每个问题单独一行，以 '- ' 开头。",
        "synthesize_prompt": "根据以下多轮PEST分析问答记录，生成一个结构化的思维导图。要求：\n1. 使用 Mermaid mindmap 语法\n2. 以原始主题为根节点，PEST为一级分支\n3. 至少3层深度\n4. 中文输出\n5. 每个节点简洁（10字以内）\n\n仅输出 mindmap 代码块的内容。",
    },
    "porter": {
        "name": "波特五力",
        "description": "竞争对手、新进入者、替代品、供应商、购买者 五力分析",
        "first_round_prompt": "针对这个主题/行业，生成波特五力框架的5组问题：\n- 现有竞争者（2个问题）\n- 潜在进入者（2个问题）\n- 替代品威胁（1个问题）\n- 供应商议价力（1个问题）\n- 购买者议价力（1个问题）\n每个问题单独一行，以 '- ' 开头。",
        "deepen_prompt": "基于用户对五力各维度的回答，对薄弱环节提出3-5个深层次追问。每个问题单独一行，以 '- ' 开头。",
        "synthesize_prompt": "根据以下多轮五力分析问答记录，生成一个结构化的思维导图。要求：\n1. 使用 Mermaid mindmap 语法\n2. 以行业/主题为根节点，五力为一级分支\n3. 至少3层深度\n4. 中文输出\n5. 每个节点简洁（10字以内）\n\n仅输出 mindmap 代码块的内容。",
    },
    "stp": {
        "name": "STP 战略",
        "description": "市场细分(S)、目标市场(T)、定位(P) 营销战略分析",
        "first_round_prompt": "针对这个主题/产品，生成STP框架的3组问题：\n- S-Segmentation 市场细分（3个问题）\n- T-Targeting 目标市场（2个问题）\n- P-Positioning 市场定位（2个问题）\n每个问题单独一行，以 '- ' 开头。",
        "deepen_prompt": "基于用户对STP各维度的回答，对关键假设提出3-5个深层次追问。每个问题单独一行，以 '- ' 开头。",
        "synthesize_prompt": "根据以下多轮STP分析问答记录，生成一个结构化的思维导图。要求：\n1. 使用 Mermaid mindmap 语法\n2. 以产品/主题为根节点，STP为一级分支\n3. 至少3层深度\n4. 中文输出\n5. 每个节点简洁（10字以内）\n\n仅输出 mindmap 代码块的内容。",
    },
    "free": {
        "name": "自由发散",
        "description": "完全开放的头脑风暴，无预设框架",
        "first_round_prompt": "针对这个主题，请生成5-7个最具启发性的开放式问题，激发用户的创造力和发散思维。问题应该有跳跃性，不要局限于常规。每个问题单独一行，以 '- ' 开头。",
        "deepen_prompt": "根据用户上一轮的回答中出现的创意火花，生成3-5个更有想象力的追问。鼓励用户跳出常规思维，可以包括反事实假设（what if）、跨界联想等。每个问题单独一行，以 '- ' 开头。",
        "synthesize_prompt": "根据以下多轮自由发散问答记录，生成一个结构化的思维导图。要求：\n1. 使用 Mermaid mindmap 语法\n2. 以原始主题为根节点\n3. 至少3层深度\n4. 中文输出\n5. 每个节点简洁（10字以内）\n\n仅输出 mindmap 代码块的内容。",
    },
}


class AIClient:
    """DeepSeek API 客户端."""
    
    def __init__(self):
        if not DEEPSEEK_API_KEY:
            raise RuntimeError(
                "DEEPSEEK_API_KEY 环境变量未设置。\n"
                "获取 API Key: https://platform.deepseek.com/api_keys\n"
                "设置: $env:DEEPSEEK_API_KEY='sk-...'"
            )
        from openai import OpenAI
        self.client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL,
        )
    
    def chat(self, system_prompt: str, user_message: str, 
             temperature: float = 1.0, max_tokens: int = 2000) -> str:
        """调用 DeepSeek API 进行单轮对话."""
        try:
            resp = self.client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                extra_body={"thinking": {"type": "disabled"}},
            )
            return resp.choices[0].message.content or ""
        except Exception as e:
            return f"[API 错误] {e}"


def parse_questions(response: str) -> list[str]:
    """从 AI 回复中解析出问题列表."""
    questions = []
    for line in response.split("\n"):
        stripped = line.strip()
        if stripped.startswith("- ") or stripped.startswith("-"):
            q = stripped.lstrip("- ").lstrip("-").strip()
            if q and len(q) > 5:
                questions.append(q)
    return questions


def print_banner(text: str, width: int = 60):
    """打印醒目标题."""
    print()
    print("=" * width)
    print(f"  {text}")
    print("=" * width)


def print_question(num: int, total: int, question: str):
    """打印格式化问题."""
    wrapped = textwrap.fill(question, width=55, initial_indent="    ", subsequent_indent="      ")
    print(f"\n  [{num}/{total}] {wrapped}")


def run_brainstorm(topic: str, mode: str = "general", depth: int = 3):
    """主头脑风暴流程."""
    ai = AIClient()
    framework = FRAMEWORKS[mode]
    history = []  # (round, question, answer)
    
    print_banner(f"AI 头脑风暴 - {framework['name']}")
    print(f"\n  主题: {topic}")
    print(f"  深度: {depth} 轮")
    print(f"  模型: {DEEPSEEK_MODEL}")
    print()
    print(f"  💡 输入 'skip' 跳过问题 | 'back' 返回修改上一答案 | 'quit' 退出")
    print()
    
    # ---- 第 1 轮: 初始问题 ----
    print_banner(f"第 1 轮 · 初始探索", 50)
    
    resp = ai.chat(
        system_prompt="你是一个专业的头脑风暴引导者，擅长提出有洞察力的问题帮助用户深入思考。请用中文回答。",
        user_message=f"主题：{topic}\n\n{framework['first_round_prompt']}",
        temperature=1.2,
    )
    
    questions = parse_questions(resp)
    if not questions:
        questions = ["请描述你对这个主题的核心想法。", "你认为这个主题最大的挑战是什么？"]
    
    for i, q in enumerate(questions):
        print_question(i + 1, len(questions), q)
        answer = input("\n  → 你的回答: ").strip()
        
        if answer.lower() == "quit":
            print("\n  [已退出]")
            return None
        elif answer.lower() == "skip":
            history.append((1, q, "[已跳过]"))
            continue
        elif answer.lower() == "back" and history:
            history.pop()
            print(f"\n  [已删除上一答案，请重新回答]")
            answer = input("  → 你的回答: ").strip()
        
        history.append((1, q, answer))
    
    # ---- 第 2-N 轮: 深层追问 ----
    for round_num in range(2, depth + 1):
        print_banner(f"第 {round_num} 轮 · 深层追问", 50)
        
        # 构建上下文
        context_parts = []
        for rn, q, a in history:
            context_parts.append(f"Q: {q}\nA: {a}")
        context = "\n\n".join(context_parts)
        
        resp = ai.chat(
            system_prompt="你是一个专业的头脑风暴引导者，擅长基于用户已有的回答发现薄弱环节并提出深层次的追问。你的每次追问应比上一轮更具体、更有洞察力。请用中文回答。",
            user_message=f"原始主题：{topic}\n\n以下是用户的多轮问答记录：\n\n{context}\n\n{framework['deepen_prompt']}",
            temperature=1.0,
        )
        
        questions = parse_questions(resp)
        if not questions:
            print("\n  [本轮无更多问题，进入下一阶段]")
            continue
        
        for i, q in enumerate(questions):
            print_question(i + 1, len(questions), q)
            answer = input("\n  → 你的回答: ").strip()
            
            if answer.lower() == "quit":
                print("\n  [已退出]")
                return None
            elif answer.lower() == "skip":
                history.append((round_num, q, "[已跳过]"))
                continue
            elif answer.lower() == "back" and history:
                history.pop()
                print(f"\n  [已删除上一答案，请重新回答]")
                answer = input("  → 你的回答: ").strip()
            
            history.append((round_num, q, answer))
    
    # ---- 合成: 生成思维导图 ----
    print_banner("合成思维导图...", 50)
    
    context_parts = []
    for rn, q, a in history:
        context_parts.append(f"[第{rn}轮] Q: {q}\nA: {a}")
    context = "\n\n".join(context_parts)
    
    resp = ai.chat(
        system_prompt="你是一个专业的思维导图生成器。请根据对话内容生成精确的 Mermaid mindmap 格式思维导图。",
        user_message=f"原始主题：{topic}\n\n完整问答记录：\n\n{context}\n\n{framework['synthesize_prompt']}",
        temperature=0.7,
        max_tokens=3000,
    )
    
    # 提取 mindmap 代码
    mindmap_code = extract_mindmap(resp)
    
    print()
    print("─" * 50)
    print("  生成的思维导图 (Mermaid 语法):")
    print("─" * 50)
    print(mindmap_code)
    print("─" * 50)
    
    return mindmap_code, history


def extract_mindmap(response: str) -> str:
    """从 AI 回复中提取 mindmap 代码块."""
    lines = response.split("\n")
    in_block = False
    block_lines = []
    
    for line in lines:
        if line.strip().startswith("```"):
            if in_block:
                break
            in_block = True
            continue
        if in_block:
            block_lines.append(line)
    
    if block_lines:
        return "\n".join(block_lines)
    
    # 如果没有代码块，尝试直接解析
    # 寻找 "mindmap" 关键字
    mindmap_start = -1
    for i, line in enumerate(lines):
        if line.strip() == "mindmap" or line.strip().startswith("mindmap"):
            mindmap_start = i
            break
    
    if mindmap_start >= 0:
        return "\n".join(lines[mindmap_start:])
    
    return response


def save_session(topic: str, mode: str, depth: int, mindmap_code: str, history: list):
    """保存头脑风暴会话."""
    SESSION_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = topic.replace(" ", "_").replace("/", "_")[:30]
    
    # 保存完整会话 JSON
    session = {
        "topic": topic,
        "mode": mode,
        "depth": depth,
        "timestamp": datetime.now().isoformat(),
        "model": DEEPSEEK_MODEL,
        "history": [],
        "mindmap_code": mindmap_code,
    }
    for rn, q, a in history:
        session["history"].append({"round": rn, "question": q, "answer": a})
    
    json_path = SESSION_DIR / f"{safe_topic}_{ts}.json"
    json_path.write_text(json.dumps(session, ensure_ascii=False, indent=2), encoding="utf-8")
    
    # 保存 Mermaid 思维导图
    md_path = OUTPUT_DIR / f"{safe_topic}_{ts}.mm.md"
    md_path.write_text(mindmap_code, encoding="utf-8")
    
    return json_path, md_path


def render_mindmap(mindmap_code: str, output_name: str):
    """使用 mindmap_brainstorm.py 渲染可视导图."""
    try:
        from termaid import render
        print("\n  [终端导图预览]")
        print(render(mindmap_code))
    except ImportError:
        print("\n  [提示] 安装 termaid 可预览终端导图: pip install termaid")
    
    try:
        import graphviz
        from pathlib import Path
        # 简单 graphviz 渲染
        # (使用已有的 mindmap_brainstorm.py 逻辑)
        script = WORKSPACE / "mindmap_brainstorm.py"
        if script.exists():
            import subprocess
            # 写入临时文件
            tmp_md = OUTPUT_DIR / f"_tmp_{output_name}.md"
            tmp_md.write_text(mindmap_code, encoding="utf-8")
            subprocess.run([
                sys.executable, str(script),
                "-f", str(tmp_md),
                "--no-terminal",
                "--output", output_name,
            ], capture_output=True, timeout=30)
            tmp_md.unlink(missing_ok=True)
            print(f"  [SVG 导图] 已保存到 brainstorm_outputs/{output_name}.svg")
    except Exception:
        pass


# ---- CLI ----
def main():
    parser = argparse.ArgumentParser(
        description="AI 头脑风暴助手 - 基于 DeepSeek API 的交互式多层次头脑风暴",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python ai_brainstorm.py                                           # 交互式输入主题
  python ai_brainstorm.py -t "智能家具插座创业计划"                 # 指定主题
  python ai_brainstorm.py -t "PRML复习策略" --mode swot --depth 2  # SWOT分析 2轮
  python ai_brainstorm.py -t "电池技术趋势" --mode pest            # PEST分析
  python ai_brainstorm.py -t "新餐厅定位" --mode stp               # STP战略
  python ai_brainstorm.py -t "无聊的创意" --mode free --depth 3    # 自由发散3轮
        """,
    )
    parser.add_argument("-t", "--topic", help="头脑风暴主题")
    parser.add_argument(
        "-m", "--mode", choices=list(FRAMEWORKS.keys()), default="general",
        help="思维框架 (默认: general)",
    )
    parser.add_argument(
        "-d", "--depth", type=int, default=3, choices=range(1, 6),
        help="追问轮数 1-5 (默认: 3)",
    )
    parser.add_argument(
        "--list-frameworks", action="store_true",
        help="列出所有可用的思维框架",
    )
    parser.add_argument(
        "--no-render", action="store_true",
        help="不渲染终端导图预览",
    )
    
    args = parser.parse_args()
    
    if args.list_frameworks:
        print("\n可用的思维框架：")
        for key, fw in FRAMEWORKS.items():
            print(f"  {key:10s} - {fw['name']:10s} | {fw['description']}")
        return
    
    # 获取主题
    topic = args.topic
    if not topic:
        print_banner("AI 头脑风暴助手")
        print("\n  可用的思维框架：")
        for key, fw in FRAMEWORKS.items():
            print(f"    [{key}] {fw['name']} - {fw['description']}")
        print()
        topic = input("  → 请输入头脑风暴主题: ").strip()
        if not topic:
            print("  错误: 主题不能为空")
            sys.exit(1)
        
        mode_choice = input(f"  → 选择思维框架 [{args.mode}]: ").strip().lower()
        if mode_choice in FRAMEWORKS:
            args.mode = mode_choice
    
    # 执行
    result = run_brainstorm(topic, args.mode, args.depth)
    
    if result is None:
        print("\n  头脑风暴已取消。")
        return
    
    mindmap_code, history = result
    
    # 保存
    json_path, md_path = save_session(topic, args.mode, args.depth, mindmap_code, history)
    print(f"\n  [保存] 会话记录: {json_path}")
    print(f"  [保存] 导图源文件: {md_path}")
    
    # 渲染
    if not args.no_render:
        safe_topic = topic.replace(" ", "_").replace("/", "_")[:20]
        ts = datetime.now().strftime("%H%M%S")
        render_mindmap(mindmap_code, f"{safe_topic}_{ts}")
    
    print(f"\n  [完成] 头脑风暴结束！共 {sum(1 for _, _, a in history if a != '[已跳过]')} 个有效回答。")


if __name__ == "__main__":
    main()
