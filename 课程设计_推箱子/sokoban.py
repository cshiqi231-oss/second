# -*- coding: utf-8 -*-
"""
推箱子 (Sokoban) 核心游戏引擎
=============================
数据结构课程设计 — 题目二

数据结构设计:
  - 游戏状态: 使用不可变元组 (player_pos, frozenset(box_positions))
    · player_pos: (row, col) — 玩家坐标
    · frozenset(box_positions): 不可变集合 — 箱子位置集合
    · 元组可哈希，用于 BFS/A* 搜索的 visited 集合去重
  - 关卡网格: 二维字符列表 grid[row][col]
    · '#' = 墙壁, '-' = 地板, '.' = 目标点
    · '@' = 玩家, '$' = 箱子, '*' = 箱子在目标上, '+' = 玩家在目标上
  - 辅助集合: walls (墙壁), goals (目标点), walkable (可通行位置)
    · 使用 set 加速 O(1) 查找

移动规则:
  - 玩家可向上下左右移动一格
  - 若前方是箱子且箱子前方是空地/目标点 → 推动箱子
  - 若前方是墙壁或两个连续箱子 → 无法移动
"""


# ============================================================
# 方向定义
# ============================================================

# 方向 → (行偏移, 列偏移) 映射
DIRECTION_DELTAS = {
    'U': (-1, 0),   # 上 (Up)
    'D': (1, 0),    # 下 (Down)
    'L': (0, -1),   # 左 (Left)
    'R': (0, 1),    # 右 (Right)
}

# 反向映射：偏移 → 方向字符
DELTA_TO_DIR = {v: k for k, v in DIRECTION_DELTAS.items()}

# 方向的中文名称（用于显示）
DIR_NAMES = {'U': '上', 'D': '下', 'L': '左', 'R': '右'}


class SokobanGame:
    """
    推箱子游戏核心类

    负责：
    - 关卡初始化与状态管理
    - 移动规则验证与执行
    - 胜负判定
    - 状态序列化/反序列化（用于搜索算法）

    Attributes:
        grid:       二维字符列表 [row][col]，存储原始地图
        height:     地图高度（行数）
        width:      地图宽度（列数）
        walls:      墙壁位置集合 set of (row, col)
        goals:      目标点位置集合 set of (row, col)
        walkable:   可通行位置集合 set of (row, col)
        player:     玩家当前位置 (row, col)
        boxes:      箱子位置集合 set of (row, col)
        title:      关卡标题
        author:     关卡作者
        source:     关卡来源
        initial_state: 初始状态元组 (player, frozenset(boxes))
        state:      当前状态元组 (player, frozenset(boxes))
        move_history: 移动历史列表
        step_count: 步数计数器
        push_count: 推箱次数计数器
    """

    def __init__(self, level_data):
        """
        初始化游戏

        Args:
            level_data: dict 包含:
                - 'map': 二维字符列表 grid[row][col] (必需)
                - 'player': (row, col) 玩家初始位置
                - 'boxes': list of (row, col) 箱子初始位置
                - 'goals': list of (row, col) 目标点位置
                - 'height', 'width': 地图尺寸
                - 'title', 'author', 'source': 元信息 (可选)
        """
        # ---- 判断数据格式并解析 ----
        if 'player' in level_data and 'boxes' in level_data and 'height' in level_data:
            # 已解析的完整数据
            self.grid = level_data['map']
            self.height = level_data['height']
            self.width = level_data['width']
            self.player = level_data['player']
            self.boxes = set(level_data['boxes'])
            self.goals = set(level_data['goals'])
        else:
            # 原始 XSB map 列表 → 需要解析
            from levels import parse_xsb
            xsb_text = '\n'.join(level_data['map'])
            parsed = parse_xsb(xsb_text)
            if parsed is None:
                raise ValueError(f"无法解析关卡数据: {level_data.get('title', '未知')}")
            self.grid = parsed['map']
            self.height = parsed['height']
            self.width = parsed['width']
            self.player = parsed['player']
            self.boxes = set(parsed['boxes'])
            self.goals = set(parsed['goals'])

        # ---- 元信息 ----
        self.title = level_data.get('title', '未命名关卡')
        self.author = level_data.get('author', '未知')
        self.source = level_data.get('source', '')

        # ---- 辅助查找集合 (O(1) 查询) ----
        self._init_auxiliary_sets()

        # ---- 状态初始化 ----
        self.initial_state = self.get_state()
        self.state = self.initial_state
        self.move_history = []   # 每一步的移动方向
        self.step_count = 0
        self.push_count = 0

    def _init_auxiliary_sets(self):
        """初始化墙壁、可通行区域集合"""
        self.walls = set()
        self.walkable = set()
        for r in range(self.height):
            for c in range(self.width):
                ch = self.grid[r][c]
                if ch == '#':
                    self.walls.add((r, c))
                else:
                    self.walkable.add((r, c))

    # ============================================================
    # 状态管理
    # ============================================================

    def get_state(self):
        """
        获取当前不可变状态（用于搜索去重）

        frozenset 可哈希 → 适用于 BFS visited 集合
        元组可哈希 → 适用于 A* 优先队列

        Returns:
            tuple: (player_pos, frozenset(box_positions))
        """
        return (self.player, frozenset(self.boxes))

    def set_state(self, state):
        """
        恢复到指定状态

        Args:
            state: tuple (player_pos, frozenset(box_positions))
        """
        self.player, box_fs = state
        self.boxes = set(box_fs)
        self.state = state

    def reset(self):
        """重置到初始状态"""
        self.set_state(self.initial_state)
        self.move_history = []
        self.step_count = 0
        self.push_count = 0

    # ============================================================
    # 移动逻辑
    # ============================================================

    def can_move(self, direction):
        """
        检查玩家能否向指定方向移动

        Args:
            direction: 'U' | 'D' | 'L' | 'R'

        Returns:
            bool: 是否可以移动
        """
        dr, dc = DIRECTION_DELTAS[direction]
        new_r, new_c = self.player[0] + dr, self.player[1] + dc

        # 检查目标位置是否在可通行区域
        if (new_r, new_c) in self.walls:
            return False

        # 检查目标位置是否有箱子
        if (new_r, new_c) in self.boxes:
            # 箱子前方位置
            box_new_r, box_new_c = new_r + dr, new_c + dc
            # 箱子前方必须是可通行的（非墙壁）且没有其他箱子
            if (box_new_r, box_new_c) in self.walls:
                return False
            if (box_new_r, box_new_c) in self.boxes:
                return False
            return True

        # 空地（无箱子）→ 可以移动
        return True

    def move(self, direction):
        """
        尝试向指定方向移动

        Args:
            direction: 'U' | 'D' | 'L' | 'R'

        Returns:
            bool: 移动是否成功
        """
        if not self.can_move(direction):
            return False

        dr, dc = DIRECTION_DELTAS[direction]
        new_r, new_c = self.player[0] + dr, self.player[1] + dc

        # 检查是否推动箱子
        pushed = False
        if (new_r, new_c) in self.boxes:
            # 推动箱子
            box_old = (new_r, new_c)
            box_new = (new_r + dr, new_c + dc)
            self.boxes.remove(box_old)
            self.boxes.add(box_new)
            pushed = True
            self.push_count += 1

        # 移动玩家
        self.player = (new_r, new_c)
        self.step_count += 1
        self.move_history.append(direction)
        self.state = self.get_state()

        return True

    def get_valid_moves(self):
        """
        获取当前状态所有合法的移动

        用于搜索算法生成后继状态。

        Returns:
            list of (direction_char, new_state_tuple):
                每个元素为 (移动方向, 移动后的状态元组)
        """
        valid = []
        for direction in DIRECTION_DELTAS:
            if self.can_move(direction):
                # 模拟移动，获取新状态
                old_player, old_boxes = self.player, self.boxes.copy()
                self.move(direction)
                new_state = self.get_state()
                # 恢复状态
                self.player = old_player
                self.boxes = old_boxes
                self.state = (old_player, frozenset(old_boxes))
                valid.append((direction, new_state))
        return valid

    # ============================================================
    # 胜负判定
    # ============================================================

    def is_solved(self):
        """
        判断当前是否胜利（所有箱子都在目标点上）

        Returns:
            bool: 是否通关
        """
        return self.boxes == self.goals

    def boxes_on_goals(self):
        """
        返回当前在目标点上的箱子数量

        Returns:
            int: 已到位的箱子数
        """
        return len(self.boxes & self.goals)

    # ============================================================
    # 显示/调试
    # ============================================================

    def get_display_grid(self):
        """
        获取当前状态的显示网格

        将玩家、箱子渲染到基础地板网格上。

        Returns:
            list of list of char: 当前可视状态
        """
        # 从原始网格复制地板和墙壁
        display = []
        for r in range(self.height):
            row = []
            for c in range(self.width):
                ch = self.grid[r][c]
                # 重置动态元素位置为地板
                if ch in '@$*+':
                    ch = '-' if ch in '@$' else '.'
                row.append(ch)
            display.append(row)

        # 放置箱子
        for (r, c) in self.boxes:
            if (r, c) in self.goals:
                display[r][c] = '*'   # 箱子在目标上
            else:
                display[r][c] = '$'   # 箱子在地板上

        # 放置玩家
        pr, pc = self.player
        if (pr, pc) in self.goals:
            display[pr][pc] = '+'     # 玩家在目标上
        else:
            display[pr][pc] = '@'     # 玩家在地板上

        return display

    def print_grid(self):
        """在控制台打印当前游戏状态"""
        display = self.get_display_grid()
        for row in display:
            print(''.join(row))
        print(f"步数: {self.step_count}, 推箱: {self.push_count}, "
              f"已到位: {self.boxes_on_goals()}/{len(self.goals)}")

    # ============================================================
    # 解法执行与验证
    # ============================================================

    def apply_solution(self, solution_str):
        """
        执行一串解法指令

        Args:
            solution_str: 移动序列字符串，如 "LULDDDRU..."
                         小写 = 纯移动, 大写 = 推动箱子

        Returns:
            bool: 执行完毕后是否通关
        """
        self.reset()
        for ch in solution_str:
            direction = ch.upper()
            if direction in DIRECTION_DELTAS:
                self.move(direction)
            else:
                print(f"警告: 忽略无效移动指令 '{ch}'")
        return self.is_solved()

    def get_stats(self):
        """获取游戏统计信息"""
        return {
            'steps': self.step_count,
            'pushes': self.push_count,
            'boxes_total': len(self.goals),
            'boxes_done': self.boxes_on_goals(),
            'solved': self.is_solved(),
        }


# ============================================================
# 辅助函数
# ============================================================

def get_push_count(solution_str):
    """
    从解法字符串中统计推箱次数

    约定: 大写字母 = 推动箱子, 小写字母 = 纯移动
    """
    return sum(1 for c in solution_str if c.isupper())
