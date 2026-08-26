# -*- coding: utf-8 -*-
"""
推箱子 (Sokoban) 课程设计 — 主程序
==================================
数据结构课程设计 — 题目二

用法:
  python main.py                         批量求解所有关卡
  python main.py --gui <N>              运行关卡 N 的图形界面
  python main.py --demo <N>             自动演示关卡 N 的求解过程
  python main.py --level <N>            求解单个关卡并显示答案
  python main.py --category zodiac      仅求解指定类别关卡
  python main.py --help                 显示帮助信息

关卡索引:
  0-7   : box_it 基础关卡
  8-11  : zodiac 十二生肖
  12-14 : bestof2013 2013精选

输出:
  - 每个关卡的求解结果（成功/失败、步数、推箱次数、耗时）
  - 完整解法序列（LURD 格式）
  - results/ 目录下的详细结果文件
"""

import sys
import os
import time

# 确保项目目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sokoban import SokobanGame, get_push_count
from solver import solve, print_solution_summary
from levels import (
    get_all_levels, get_levels_by_category,
    get_level_count, print_level_info,
    BOX_IT_LEVELS, ZODIAC_LEVELS, BEST_OF_2013_LEVELS,
)


# ============================================================
# 配置
# ============================================================

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')
os.makedirs(RESULTS_DIR, exist_ok=True)


# ============================================================
# 求解单个关卡
# ============================================================

def solve_single_level(level_data, idx, algorithm='astar', max_states=500000, timeout=60):
    """
    求解单个关卡

    Args:
        level_data: 关卡数据 dict
        idx: 关卡编号
        algorithm: 求解算法
        max_states: 最大探索状态数
        timeout: 超时时间(秒)

    Returns:
        dict: 求解结果摘要
    """
    title = level_data.get('title', f'Level {idx}')

    # 创建游戏实例
    game = SokobanGame(level_data)

    # 验证箱子数与目标点数是否匹配
    if len(game.boxes) != len(game.goals):
        return {
            'index': idx,
            'title': title,
            'solved': False,
            'error': f'箱子数({len(game.boxes)})与目标点数({len(game.goals)})不匹配',
            'width': game.width,
            'height': game.height,
            'boxes': len(game.boxes),
            'goals': len(game.goals),
            'solution': '',
            'steps': 0,
            'pushes': 0,
            'states': 0,
            'time': 0,
        }

    # 求解
    start = time.time()
    result = solve(game, algorithm=algorithm, max_states=max_states, timeout=timeout)

    return {
        'index': idx,
        'title': title,
        'width': game.width,
        'height': game.height,
        'boxes': len(game.boxes),
        'goals': len(game.goals),
        'solved': result['solved'],
        'solution': result['solution'],
        'steps': len(result['solution']) if result['solution'] else 0,
        'pushes': get_push_count(result['solution']) if result['solution'] else 0,
        'states': result['states'],
        'time': result['time'],
        'algorithm': result['algorithm'],
        'source': level_data.get('source', ''),
        'author': level_data.get('author', ''),
        'error': result.get('error', '') if not result['solved'] else '',
    }


# ============================================================
# 批量求解
# ============================================================

def solve_all_levels(category='all', algorithm='astar', verbose=True):
    """
    批量求解关卡

    Args:
        category: 关卡类别 ('basic', 'zodiac', 'bestof2013', 'all')
        algorithm: 求解算法
        verbose: 是否打印详细信息

    Returns:
        list of dict: 所有关卡的求解结果
    """
    levels = get_levels_by_category(category)
    total = len(levels)

    if verbose:
        print(f"\n{'='*70}")
        print(f"  推箱子 (Sokoban) 批量求解器")
        print(f"  关卡类别: {category}  |  关卡数: {total}  |  算法: {algorithm}")
        print(f"{'='*70}")

    results = []
    solved_count = 0
    total_time = 0.0
    total_states = 0

    for idx, level_data in enumerate(levels):
        if verbose:
            print(f"\n[{idx}] {level_data['title']} ...", end=' ', flush=True)

        result = solve_single_level(level_data, idx, algorithm=algorithm)

        if verbose:
            if result['solved']:
                print(f"✅ 成功 | {result['steps']}步 (推{result['pushes']}次) | "
                      f"{result['states']:,}状态 | {result['time']:.1f}s")
            else:
                print(f"❌ 失败 | {result.get('error','?')} | "
                      f"{result['states']:,}状态 | {result['time']:.1f}s")

        results.append(result)
        if result['solved']:
            solved_count += 1
        total_time += result['time']
        total_states += result['states']

    # 打印总结
    if verbose:
        print(f"\n{'='*70}")
        print(f"  求解完成: {solved_count}/{total} 成功")
        print(f"  总耗时: {total_time:.1f}s  |  总探索状态: {total_states:,}")
        print(f"{'='*70}")

    return results


# ============================================================
# 结果输出
# ============================================================

def save_results(results, category='all'):
    """保存结果到文件"""
    timestamp = time.strftime('%Y%m%d_%H%M%S')
    filename = os.path.join(RESULTS_DIR, f'results_{category}_{timestamp}.txt')

    with open(filename, 'w', encoding='utf-8') as f:
        f.write("=" * 70 + "\n")
        f.write("推箱子 (Sokoban) 求解结果\n")
        f.write(f"关卡类别: {category}\n")
        f.write(f"生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 70 + "\n\n")

        solved_count = 0
        for r in results:
            status = '✅ 成功' if r['solved'] else '❌ 失败'
            f.write(f"[{r['index']}] {r['title']}\n")
            f.write(f"    地图: {r['width']}x{r['height']}  箱子: {r['boxes']}  状态: {status}\n")
            if r['solved']:
                f.write(f"    步数: {r['steps']} (推箱: {r['pushes']}次)\n")
                f.write(f"    解法: {r['solution']}\n")
                f.write(f"    探索: {r['states']:,}状态  耗时: {r['time']:.2f}s  算法: {r['algorithm']}\n")
                solved_count += 1
            else:
                f.write(f"    原因: {r.get('error','未知')}\n")
                f.write(f"    探索: {r['states']:,}状态  耗时: {r['time']:.2f}s\n")
            f.write("\n")

        f.write("-" * 70 + "\n")
        f.write(f"总计: {solved_count}/{len(results)} 成功\n")

    print(f"\n结果已保存到: {filename}")
    return filename


def export_solutions(results, category='all'):
    """导出解法序列（仅成功关卡）"""
    timestamp = time.strftime('%Y%m%d_%H%M%S')
    filename = os.path.join(RESULTS_DIR, f'solutions_{category}_{timestamp}.txt')

    with open(filename, 'w', encoding='utf-8') as f:
        for r in results:
            if r['solved']:
                f.write(f"; [{r['index']}] {r['title']}\n")
                f.write(f"; 步数: {r['steps']}, 推箱: {r['pushes']}次\n")
                f.write(f"{r['solution']}\n\n")

    print(f"解法序列已保存到: {filename}")
    return filename


def print_all_solutions(results):
    """友好打印所有解法"""
    print(f"\n{'='*70}")
    print("  所有成功关卡的解法（答案）:")
    print(f"{'='*70}")
    for r in results:
        if r['solved']:
            print(f"\n[{r['index']}] {r['title']}")
            print(f"    步数: {r['steps']}  |  推箱: {r['pushes']}次  |  "
                  f"状态: {r['states']:,}  |  耗时: {r['time']:.1f}s")
            sol = r['solution']
            if len(sol) <= 100:
                print(f"    答案: {sol}")
            else:
                print(f"    答案: {sol[:80]} ... (共{len(sol)}步)")
    print(f"\n{'='*70}")


# ============================================================
# GUI 模式
# ============================================================

def run_gui(level_idx=0, category='all'):
    """运行图形界面"""
    from gui import SokobanGUI

    levels = get_levels_by_category(category)
    if level_idx < 0 or level_idx >= len(levels):
        print(f"无效关卡编号: {level_idx} (共 {len(levels)} 个关卡)")
        return

    level_data = levels[level_idx]
    print(f"启动图形界面: [{level_idx}] {level_data['title']}")

    game = SokobanGame(level_data)
    gui = SokobanGUI(game)

    # 自动求解并设置解法
    print("正在求解...", end=' ', flush=True)
    result = solve(game, algorithm='astar')
    if result['solved']:
        print(f"成功! {len(result['solution'])} 步")
        gui.set_solution(result['solution'])
    else:
        print(f"未能求解 ({result.get('error','?')})")

    gui.run()


def run_demo(level_idx=0, category='all', speed=0.12):
    """自动演示求解过程"""
    from gui import SokobanGUI

    levels = get_levels_by_category(category)
    if level_idx < 0 or level_idx >= len(levels):
        print(f"无效关卡编号: {level_idx} (共 {len(levels)} 个关卡)")
        return

    level_data = levels[level_idx]
    print(f"自动演示: [{level_idx}] {level_data['title']}")

    game = SokobanGame(level_data)
    gui = SokobanGUI(game)

    # 求解
    print("正在求解...", end=' ', flush=True)
    result = solve(game, algorithm='astar')
    if result['solved']:
        print(f"成功! {len(result['solution'])} 步")
        gui.auto_demo(result['solution'], speed=speed)
    else:
        print(f"未能求解 ({result.get('error','?')})")
        gui.run()  # 仍然可以手动玩


# ============================================================
# 命令行解析
# ============================================================

def print_usage():
    """打印使用说明"""
    print("""
推箱子 (Sokoban) 课程设计 — 命令行工具
========================================

用法:
  python main.py [选项]

选项:
  --help, -h              显示此帮助信息
  --gui <N>               运行关卡 N 的图形界面 (键盘控制)
  --demo <N>              自动演示关卡 N 的求解过程
  --level <N>             仅求解并打印关卡 N
  --category <name>       指定关卡类别: basic, zodiac, bestof2013, all (默认)
  --algorithm <name>      求解算法: bfs, astar, auto (默认: astar)
  --speed <seconds>       自动演示速度 (默认: 0.12秒/步)
  --solutions             求解所有关卡后打印答案
  --no-gui                不启动GUI (仅求解)

关卡编号:
  0-7   : box_it 基础关卡 (8个)
  8-11  : zodiac 十二生肖 (4个)
  12-14 : bestof2013 2013精选 (3个)

示例:
  python main.py                              批量求解所有15个关卡
  python main.py --gui 0                      打开第1关的图形界面
  python main.py --demo 8                     自动演示十二生肖第1关
  python main.py --level 12 --solutions       求解并显示2013精选第1关答案
  python main.py --category zodiac            仅求解十二生肖关卡
""")


def main():
    """主入口"""
    args = sys.argv[1:]

    # 默认参数
    category = 'all'
    algorithm = 'astar'
    speed = 0.12
    show_solutions = False

    # 解析命令行参数
    i = 0
    while i < len(args):
        arg = args[i]

        if arg in ('--help', '-h'):
            print_usage()
            return

        elif arg == '--gui':
            if i + 1 < len(args):
                run_gui(int(args[i + 1]), category)
                return
            else:
                print("错误: --gui 需要关卡编号")
                return

        elif arg == '--demo':
            if i + 1 < len(args):
                run_demo(int(args[i + 1]), category, speed)
                return
            else:
                print("错误: --demo 需要关卡编号")
                return

        elif arg == '--level':
            if i + 1 < len(args):
                level_idx = int(args[i + 1])
                levels = get_levels_by_category(category)
                if 0 <= level_idx < len(levels):
                    result = solve_single_level(levels[level_idx], level_idx, algorithm)
                    print_solution_summary(result)
                    if result['solved']:
                        print(f"\n完整答案:\n{result['solution']}")
                    return
                else:
                    print(f"错误: 无效关卡编号 {level_idx}")
                    return
            else:
                print("错误: --level 需要关卡编号")
                return

        elif arg == '--category':
            if i + 1 < len(args):
                category = args[i + 1]
                i += 1
            else:
                print("错误: --category 需要类别名")
                return

        elif arg == '--algorithm':
            if i + 1 < len(args):
                algorithm = args[i + 1]
                i += 1

        elif arg == '--speed':
            if i + 1 < len(args):
                speed = float(args[i + 1])
                i += 1

        elif arg == '--solutions':
            show_solutions = True

        i += 1

    # 默认行为: 批量求解所有关卡
    print(f"\n{'='*70}")
    print(f"  推箱子 (Sokoban) 自动求解系统")
    print(f"  关卡类别: {category}  |  算法: {algorithm}")
    print(f"{'='*70}")

    results = solve_all_levels(category=category, algorithm=algorithm)

    # 保存结果
    save_results(results, category)
    export_solutions(results, category)

    # 打印所有解法
    if show_solutions:
        print_all_solutions(results)

    # 提示 GUI 使用方式
    solved = sum(1 for r in results if r['solved'])
    if solved > 0:
        print(f"\n提示: 使用 'python main.py --gui <N>' 查看图形界面")
        print(f"      使用 'python main.py --demo <N>' 观看自动演示")


if __name__ == '__main__':
    main()
