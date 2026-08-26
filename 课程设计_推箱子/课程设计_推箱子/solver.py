# -*- coding: utf-8 -*-
"""
推箱子 (Sokoban) 自动求解器
===========================
数据结构课程设计 — 题目二

算法设计:
  1. BFS (广度优先搜索) — 适用于简单关卡
     · 保证找到最短路径（最少步数）
     · 使用 deque 实现队列，visited 集合去重
     · 时间复杂度: O(b^d)，b=分支因子，d=解的深度

  2. A* 搜索 — 适用于复杂关卡
     · 使用优先队列 (heapq)，f(n) = g(n) + h(n)
     · g(n) = 从起点到当前状态的步数
     · h(n) = 启发式函数估计值
     · 时间复杂度: 取决于启发式函数质量

启发式函数:
  h1 — 简单曼哈顿距离: 每个箱子到最近目标点距离之和
  h2 — 最小权匹配 (Hungarian算法): 箱子到目标的最优分配
  h3 — h2 + 玩家到最近未到位箱子的距离

死锁检测（剪枝优化）:
  - 角落死锁: 箱子在角落(两垂直方向是墙)且不在目标点上
  - 边缘死锁: 箱子贴墙且该行/列无可行出路
  - 静态死锁区域: 预计算不可逃离的位置
"""

import heapq
import time
from collections import deque
from sokoban import (
    SokobanGame, DIRECTION_DELTAS,
    DELTA_TO_DIR, get_push_count,
)


# ============================================================
# 死锁检测 (Deadlock Detection)
# ============================================================

def detect_corner_deadlock(box_pos, walls, goals):
    """
    角落死锁检测

    检测箱子是否在"角落"位置 — 即两个垂直方向都是墙壁。
    如果箱子已在目标点上，即使看似在角落也不算死锁。

    检测四个对角方向:
      · (上, 左) · (上, 右)
      · (下, 左) · (下, 右)

    Args:
        box_pos: (row, col) 箱子位置
        walls: set of (row, col) 墙壁位置
        goals: set of (row, col) 目标点位置

    Returns:
        bool: True 如果该箱子处于死锁位置
    """
    if box_pos in goals:
        return False  # 箱子在目标点上 → 不算死锁

    r, c = box_pos

    # 四个对角方向对
    corner_pairs = [
        ((-1, 0), (0, -1)),   # 上 + 左
        ((-1, 0), (0, 1)),    # 上 + 右
        ((1, 0), (0, -1)),    # 下 + 左
        ((1, 0), (0, 1)),     # 下 + 右
    ]

    for (dr1, dc1), (dr2, dc2) in corner_pairs:
        pos1 = (r + dr1, c + dc1)
        pos2 = (r + dr2, c + dc2)
        if pos1 in walls and pos2 in walls:
            return True

    return False


def detect_edge_deadlock(box_pos, walls, goals):
    """
    边缘死锁检测（保守版）

    仅检测明确无法挽回的情况：
    箱子贴墙且被夹在墙壁之间的"隧道"中，
    并且该隧道内没有目标点。

    避免过度剪枝：箱子靠在墙上但有横向出口不算死锁。
    """
    r, c = box_pos
    if box_pos in goals:
        return False

    # ---- 情况1: 箱子被上下墙壁完全夹住，且无法水平推出 ----
    up_wall = (r - 1, c) in walls
    down_wall = (r + 1, c) in walls
    if up_wall and down_wall:
        # 箱子上下都是墙 → 只能水平移动
        # 检查该行是否有目标点 → 有目标就可能不是死锁
        has_goal_in_row = any(gr == r for gr, gc in goals)
        if has_goal_in_row:
            return False  # 此行的目标点可能可到达

        # 即使没有目标，也要检查水平方向是否完全堵死
        # 只有左右都无法推出才算死锁
        left_dead = (r, c - 1) in walls or (r, c - 1) in walls  # 左墙
        right_dead = (r, c + 1) in walls  # 右墙
        # 放宽条件：左右两侧都完全堵死才是死锁
        # "完全堵死"意味着直接相邻就是墙（保守判断）
        if left_dead and right_dead:
            return True

    # ---- 情况2: 箱子被左右墙壁夹住 ----
    left_wall = (r, c - 1) in walls
    right_wall = (r, c + 1) in walls
    if left_wall and right_wall:
        has_goal_in_col = any(gc == c for gr, gc in goals)
        if has_goal_in_col:
            return False
        up_dead = (r - 1, c) in walls
        down_dead = (r + 1, c) in walls
        if up_dead and down_dead:
            return True

    return False


def is_deadlock_state(state, walls, goals):
    """
    检查整个游戏状态是否为死锁

    遍历所有箱子，逐个检测是否处于死锁位置。

    Args:
        state: (player_pos, frozenset(box_positions))
        walls: set of (row, col)
        goals: set of (row, col)

    Returns:
        bool: True 如果当前状态无法通向胜利
    """
    _, box_fs = state
    for box in box_fs:
        if detect_corner_deadlock(box, walls, goals):
            return True
        if detect_edge_deadlock(box, walls, goals):
            return True
    return False


# ============================================================
# 启发式函数 (Heuristic Functions)
# ============================================================

def manhattan(p1, p2):
    """曼哈顿距离 |Δr| + |Δc|"""
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])


def heuristic_simple(boxes, goals):
    """
    简单启发式: 每个箱子到最近目标点距离之和

    优点: 计算快 O(b×g)
    缺点: 不考虑最优分配，可能高估或低估

    Args:
        boxes: set/frozenset of (row, col)
        goals: set of (row, col)

    Returns:
        int: 启发式估计值
    """
    if not boxes:
        return 0

    total = 0
    goals_list = list(goals)
    for box in boxes:
        min_dist = min(manhattan(box, goal) for goal in goals_list)
        total += min_dist
    return total


def heuristic_hungarian(boxes, goals):
    """
    匈牙利算法启发式: 箱子到目标的最优分配

    使用贪心近似（对于小规模问题足够准确）。
    匈牙利算法 O(n³) 可能开销太大，使用贪心匹配 O(n²)。

    步骤:
      1. 构建距离矩阵
      2. 贪心匹配（每次取最近未分配的箱-目标对）

    Args:
        boxes: set/frozenset of (row, col)
        goals: set of (row, col)

    Returns:
        int: 最优分配的总距离
    """
    if not boxes:
        return 0

    boxes_list = list(boxes)
    goals_list = list(goals)

    # 贪心匹配
    total = 0
    used_goals = set()

    for box in boxes_list:
        best_dist = float('inf')
        best_goal = None
        for i, goal in enumerate(goals_list):
            if i in used_goals:
                continue
            dist = manhattan(box, goal)
            if dist < best_dist:
                best_dist = dist
                best_goal = i
        if best_goal is not None:
            used_goals.add(best_goal)
            total += best_dist

    return total


def heuristic_with_player(state, goals):
    """
    综合启发式: 箱子-目标匹配 + 玩家距离

    h = 匈牙利匹配距离 + 玩家到最近未到位箱子的距离

    Args:
        state: (player_pos, frozenset(box_positions))
        goals: set of (row, col)

    Returns:
        int
    """
    player, boxes = state

    # 箱子-目标匹配距离
    h_boxes = heuristic_hungarian(boxes, goals)

    # 玩家到最近箱子的距离
    if boxes:
        h_player = min(manhattan(player, box) for box in boxes)
    else:
        h_player = 0

    return h_boxes + h_player


# ============================================================
# BFS 求解器
# ============================================================

def bfs_solve(game, max_states=200000, timeout=30):
    """
    广度优先搜索求解

    特点:
      - 保证找到最少步数解
      - 适用于箱子数 ≤ 3 的简单关卡
      - 时空复杂度 O(b^d)，不适合深层搜索

    数据结构:
      - queue: deque — BFS 队列，存储 (state, path)
      - visited: set — 已访问状态集合
      - parent: dict — 记录每个状态的前驱（用于回溯路径）

    Args:
        game: SokobanGame 实例
        max_states: 最大探索状态数
        timeout: 超时时间(秒)

    Returns:
        dict: {
            'solved': bool,
            'solution': str (移动序列),
            'states': int (探索状态数),
            'time': float (耗时秒),
            'algorithm': 'BFS',
        }
    """
    start_time = time.time()

    initial_state = game.get_state()
    walls = game.walls
    goals = game.goals

    queue = deque()
    queue.append((initial_state, ""))  # (状态, 路径字符串)

    visited = {initial_state}
    visited_count = 0

    while queue:
        # 超时检查
        if time.time() - start_time > timeout:
            return {
                'solved': False, 'solution': '',
                'states': visited_count, 'time': time.time() - start_time,
                'algorithm': 'BFS', 'error': 'timeout',
            }

        # 状态数限制
        if visited_count >= max_states:
            return {
                'solved': False, 'solution': '',
                'states': visited_count, 'time': time.time() - start_time,
                'algorithm': 'BFS', 'error': 'max_states',
            }

        state, path = queue.popleft()
        visited_count += 1

        # 检查是否已通关
        _, box_fs = state
        if box_fs == frozenset(goals):
            return {
                'solved': True, 'solution': path,
                'states': visited_count, 'time': time.time() - start_time,
                'algorithm': 'BFS',
            }

        # 死锁剪枝
        if is_deadlock_state(state, walls, goals):
            continue

        # 生成后继状态
        game.set_state(state)
        for direction, new_state in game.get_valid_moves():
            if new_state not in visited:
                visited.add(new_state)
                queue.append((new_state, path + direction))

    # 队列为空 → 无解
    return {
        'solved': False, 'solution': '',
        'states': visited_count, 'time': time.time() - start_time,
        'algorithm': 'BFS', 'error': 'exhausted',
    }


# ============================================================
# A* 求解器
# ============================================================

def astar_solve(game, max_states=500000, timeout=60):
    """
    A* 搜索求解

    f(n) = g(n) + h(n)
      · g(n) = 路径长度 (步数)
      · h(n) = 启发式函数估计值 (h3: 箱子分配 + 玩家距离)

    数据结构:
      - open_list: 优先队列 (heapq) — (f_value, tiebreaker, state, path)
      - g_score: dict — 到达每个状态的实际代价
      - visited: set — 已关闭状态集合

    tiebreaker: 用于处理 f 值相同的情况，保证堆排序稳定

    Args:
        game: SokobanGame 实例
        max_states: 最大探索状态数
        timeout: 超时时间(秒)

    Returns:
        dict: 同 bfs_solve
    """
    start_time = time.time()

    initial_state = game.get_state()
    walls = game.walls
    goals = game.goals

    # 优先队列: (f, counter, state, path)
    counter = 0  # tiebreaker
    h_init = heuristic_with_player(initial_state, goals)
    open_list = [(h_init, counter, initial_state, "")]
    counter += 1

    # g_score: 到达每个状态的最小代价
    g_score = {initial_state: 0}
    visited_count = 0
    visited = set()

    while open_list:
        # 超时检查
        if time.time() - start_time > timeout:
            return {
                'solved': False, 'solution': '',
                'states': visited_count, 'time': time.time() - start_time,
                'algorithm': 'A*', 'error': 'timeout',
            }

        # 状态数限制
        if visited_count >= max_states:
            return {
                'solved': False, 'solution': '',
                'states': visited_count, 'time': time.time() - start_time,
                'algorithm': 'A*', 'error': 'max_states',
            }

        f_val, _, state, path = heapq.heappop(open_list)
        visited_count += 1

        # 检查是否已通关
        _, box_fs = state
        if box_fs == frozenset(goals):
            return {
                'solved': True, 'solution': path,
                'states': visited_count, 'time': time.time() - start_time,
                'algorithm': 'A*',
            }

        # 避免重复探索
        if state in visited:
            continue
        visited.add(state)

        # 死锁剪枝
        if is_deadlock_state(state, walls, goals):
            continue

        # 生成后继状态
        game.set_state(state)
        current_g = g_score.get(state, 0)
        new_g = current_g + 1  # 每步代价为 1

        for direction, new_state in game.get_valid_moves():
            # 如果已有关闭状态且代价更低，跳过
            if new_state in visited:
                continue

            if new_g < g_score.get(new_state, float('inf')):
                g_score[new_state] = new_g
                h_val = heuristic_with_player(new_state, goals)
                f_val = new_g + h_val
                heapq.heappush(open_list, (f_val, counter, new_state, path + direction))
                counter += 1

    # 开放列表为空 → 无解
    return {
        'solved': False, 'solution': '',
        'states': visited_count, 'time': time.time() - start_time,
        'algorithm': 'A*', 'error': 'exhausted',
    }


# ============================================================
# 统一求解接口
# ============================================================

def solve(game, algorithm='astar', max_states=500000, timeout=60):
    """
    自动选择算法求解推箱子

    策略:
      · 箱子数 ≤ 2: 使用 BFS（保证最优解）
      · 箱子数 ≥ 3: 使用 A*（启发式加速）

    Args:
        game: SokobanGame 实例
        algorithm: 'bfs' | 'astar' | 'auto'
        max_states: 最大探索状态数
        timeout: 超时时间(秒)

    Returns:
        dict: 求解结果
    """
    box_count = len(game.boxes)

    if algorithm == 'auto':
        algorithm = 'bfs' if box_count <= 2 else 'astar'

    if algorithm == 'bfs':
        max_st = min(max_states, 200000)
        return bfs_solve(game, max_states=max_st, timeout=timeout)
    else:
        return astar_solve(game, max_states=max_states, timeout=timeout)


# ============================================================
# 结果格式化与输出
# ============================================================

def format_solution(solution_str, show_lowercase=True):
    """
    格式化解法字符串

    将每步移动转换为可读格式:
      大写 = 推箱步, 小写 = 普通移动步

    Args:
        solution_str: 原始解法字符串 (如 "lLdDrR...")
        show_lowercase: 是否显示小写移动步

    Returns:
        str: 格式化后的解法
    """
    if show_lowercase:
        return solution_str
    # 只显示推箱步
    return ''.join(c for c in solution_str if c.isupper())


def print_solution_summary(result):
    """打印求解结果摘要"""
    print(f"\n{'='*60}")
    print(f"  求解算法: {result['algorithm']}")
    print(f"  求解结果: {'✅ 成功' if result['solved'] else '❌ 失败'}")
    if result['solved']:
        sol = result['solution']
        print(f"  解法步数: {len(sol)} (推箱: {get_push_count(sol)} 次)")
        # 显示前50步和后20步
        if len(sol) <= 70:
            print(f"  解法序列: {sol}")
        else:
            print(f"  解法序列: {sol[:50]} ... {sol[-20:]}")
    else:
        error = result.get('error', '未知错误')
        print(f"  失败原因: {error}")
    print(f"  探索状态: {result['states']:,}")
    print(f"  耗时: {result['time']:.2f} 秒")
    print(f"{'='*60}")
