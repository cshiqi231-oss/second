# -*- coding: utf-8 -*-
"""
推箱子 (Sokoban) 图形界面 (Pygame)
=================================
数据结构课程设计 — 题目二

功能:
  - 关卡地图渲染 (墙壁、地板、目标点、箱子、玩家)
  - 键盘控制玩家移动 (方向键 / WASD)
  - 撤销上一步 (退格键)
  - 自动演示求解过程 (空格键)
  - 实时显示步数、推箱次数、进度
  - 胜负判定与通关提示

渲染设计:
  - 基于单元格 (cell-based) 绘制
  - 颜色区分不同元素
  - 箱子在目标点上时变绿色
  - 玩家推动箱子时有平滑动画过渡
"""

import pygame
import sys
import time
from sokoban import SokobanGame, DIRECTION_DELTAS, DIR_NAMES


# ============================================================
# 颜色定义 (RGB)
# ============================================================

COLORS = {
    'background':   (30, 30, 35),      # 深色背景
    'floor':        (220, 215, 200),    # 地板 — 米色
    'wall':         (80, 80, 90),       # 墙壁 — 深灰
    'wall_border':  (50, 50, 55),       # 墙壁边框
    'goal':         (255, 80, 80),      # 目标点 — 红色圆
    'box':          (200, 140, 60),     # 箱子 — 棕色
    'box_on_goal':  (60, 200, 80),      # 箱子在目标上 — 绿色
    'player':       (50, 120, 230),     # 玩家 — 蓝色
    'player_face':  (30, 80, 180),      # 玩家面部
    'text':         (240, 240, 240),    # 文字 — 白色
    'text_dim':     (160, 160, 160),    # 次要文字
    'info_bg':      (25, 25, 30),       # 信息栏背景
    'success_bg':   (20, 60, 30),       # 通关背景
    'highlight':    (255, 255, 100),    # 高亮 — 黄色
    'grid_line':    (60, 60, 65),       # 网格线
}

# 默认单元格像素大小
DEFAULT_CELL_SIZE = 40

# 动画参数
ANIMATION_SPEED = 0.08   # 每帧秒数（自动演示时）


class SokobanGUI:
    """
    推箱子 Pygame 图形界面

    使用方式:
        gui = SokobanGUI(game)
        gui.run()  # 进入主循环 (键盘控制模式)

        gui.auto_demo(solution_str)  # 自动演示解法
    """

    def __init__(self, game, cell_size=DEFAULT_CELL_SIZE):
        """
        初始化图形界面

        Args:
            game: SokobanGame 实例
            cell_size: 单元格像素大小 (默认 40px)
        """
        pygame.init()

        self.game = game
        self.cell_size = cell_size

        # ---- 计算窗口尺寸 ----
        self.grid_width = game.width * cell_size
        self.grid_height = game.height * cell_size
        self.info_height = 70  # 底部信息栏高度
        self.padding = 10       # 窗口内边距

        self.screen_width = self.grid_width + 2 * self.padding
        self.screen_height = self.grid_height + self.info_height + 2 * self.padding

        # ---- 创建窗口 ----
        self.screen = pygame.display.set_mode(
            (self.screen_width, self.screen_height),
            pygame.RESIZABLE
        )
        pygame.display.set_caption(f"推箱子 Sokoban — {game.title}")

        # ---- 字体 ----
        self._init_fonts()

        # ---- 图标 ----
        self.clock = pygame.time.Clock()

        # ---- 状态 ----
        self.running = True
        self.auto_playing = False
        self.auto_solution = ""
        self.auto_index = 0
        self.auto_timer = 0

        # ---- 动画 ----
        self.animating = False
        self.anim_progress = 0.0      # 0.0 → 1.0
        self.anim_from = None          # 动画起始位置
        self.anim_to = None            # 动画结束位置
        self.anim_is_box = False       # 动画对象是箱子？

        # ---- 通关状态 ----
        self.level_completed = False
        self.completion_time = 0

    def _init_fonts(self):
        """初始化中文字体"""
        # 尝试多种中文字体
        font_names = ['SimHei', 'Microsoft YaHei', 'SimSun', 'KaiTi',
                      'NSimSun', 'FangSong', 'Arial Unicode MS', None]
        self.font = None
        self.font_small = None
        for name in font_names:
            try:
                test_font = pygame.font.SysFont(name, 18)
                # 测试是否能渲染中文
                test_surf = test_font.render('推箱子', True, (255, 255, 255))
                if test_surf.get_width() > 30:
                    self.font = pygame.font.SysFont(name, 18)
                    self.font_small = pygame.font.SysFont(name, 14)
                    self.font_large = pygame.font.SysFont(name, 24)
                    break
            except Exception:
                continue

        if self.font is None:
            self.font = pygame.font.Font(None, 18)
            self.font_small = pygame.font.Font(None, 14)
            self.font_large = pygame.font.Font(None, 24)

    # ============================================================
    # 绘制方法
    # ============================================================

    def _grid_to_screen(self, r, c):
        """将网格坐标转换为屏幕坐标"""
        x = self.padding + c * self.cell_size
        y = self.padding + r * self.cell_size
        return x, y

    def _draw_background(self):
        """绘制背景"""
        self.screen.fill(COLORS['background'])

    def _draw_grid_lines(self):
        """绘制网格线"""
        for r in range(self.game.height + 1):
            y = self.padding + r * self.cell_size
            pygame.draw.line(
                self.screen, COLORS['grid_line'],
                (self.padding, y),
                (self.padding + self.grid_width, y),
                1
            )
        for c in range(self.game.width + 1):
            x = self.padding + c * self.cell_size
            pygame.draw.line(
                self.screen, COLORS['grid_line'],
                (x, self.padding),
                (x, self.padding + self.grid_height),
                1
            )

    def _draw_cell(self, r, c, color, shape='rect', radius=2):
        """
        绘制单个单元格

        Args:
            r, c: 网格坐标
            color: RGB 颜色元组
            shape: 'rect' (矩形) | 'circle' (圆形)
            radius: 圆角半径 (shape='rect' 时有效)
        """
        x, y = self._grid_to_screen(r, c)
        margin = 2
        rect = pygame.Rect(
            x + margin, y + margin,
            self.cell_size - 2 * margin,
            self.cell_size - 2 * margin
        )

        if shape == 'circle':
            center = rect.center
            radius_px = (self.cell_size - 8) // 2
            pygame.draw.circle(self.screen, color, center, radius_px)
        else:
            pygame.draw.rect(self.screen, color, rect, border_radius=radius)

    def _draw_wall(self, r, c):
        """绘制墙壁 (3D 效果)"""
        x, y = self._grid_to_screen(r, c)
        rect = pygame.Rect(x, y, self.cell_size, self.cell_size)

        # 主体
        pygame.draw.rect(self.screen, COLORS['wall'], rect)
        # 边框（深色边缘，营造3D效果）
        pygame.draw.rect(self.screen, COLORS['wall_border'], rect, 2)
        # 高光边（左上）
        highlight = pygame.Rect(x, y, self.cell_size, 3)
        pygame.draw.rect(self.screen, (110, 110, 120), highlight)
        highlight2 = pygame.Rect(x, y, 3, self.cell_size)
        pygame.draw.rect(self.screen, (110, 110, 120), highlight2)

    def _draw_floor(self, r, c):
        """绘制地板"""
        self._draw_cell(r, c, COLORS['floor'])

    def _draw_goal(self, r, c):
        """绘制目标点 (红色菱形/圆)"""
        self._draw_floor(r, c)
        self._draw_cell(r, c, COLORS['goal'], shape='circle')

    def _draw_box(self, r, c, on_goal=False):
        """
        绘制箱子

        Args:
            r, c: 网格坐标
            on_goal: 箱子是否在目标点上 (变色)
        """
        x, y = self._grid_to_screen(r, c)
        margin = 4
        rect = pygame.Rect(
            x + margin, y + margin,
            self.cell_size - 2 * margin,
            self.cell_size - 2 * margin
        )

        color = COLORS['box_on_goal'] if on_goal else COLORS['box']
        border_color = (40, 160, 60) if on_goal else (160, 100, 30)

        # 主体
        pygame.draw.rect(self.screen, color, rect, border_radius=3)
        # 边框
        pygame.draw.rect(self.screen, border_color, rect, 4, border_radius=3)
        # 十字纹理
        cx, cy = rect.centerx, rect.centery
        half = self.cell_size // 6
        pygame.draw.line(self.screen, border_color,
                         (cx - half, cy), (cx + half, cy), 2)
        pygame.draw.line(self.screen, border_color,
                         (cx, cy - half), (cx, cy + half), 2)

    def _draw_player(self, r, c, on_goal=False):
        """
        绘制玩家 (圆形 + 面部方向指示)

        Args:
            r, c: 网格坐标
            on_goal: 玩家是否站在目标点上
        """
        x, y = self._grid_to_screen(r, c)
        margin = 6
        rect = pygame.Rect(
            x + margin, y + margin,
            self.cell_size - 2 * margin,
            self.cell_size - 2 * margin
        )

        # 身体（圆形）
        center = rect.center
        radius = (self.cell_size - 14) // 2
        body_color = COLORS['player_on_goal'] if on_goal else COLORS['player']
        pygame.draw.circle(self.screen, body_color, center, radius)
        # 边框
        pygame.draw.circle(self.screen, (20, 60, 160), center, radius, 2)

        # 眼睛（两个小白点）
        eye_radius = max(3, radius // 3)
        eye_offset = radius // 2
        # 左眼
        left_eye = (center[0] - eye_offset, center[1] - eye_offset // 2)
        pygame.draw.circle(self.screen, (255, 255, 255), left_eye, eye_radius)
        # 右眼
        right_eye = (center[0] + eye_offset, center[1] - eye_offset // 2)
        pygame.draw.circle(self.screen, (255, 255, 255), right_eye, eye_radius)
        # 瞳孔
        pupil_radius = max(1, eye_radius // 2)
        pygame.draw.circle(self.screen, (0, 0, 0), left_eye, pupil_radius)
        pygame.draw.circle(self.screen, (0, 0, 0), right_eye, pupil_radius)

    def draw(self):
        """绘制完整游戏画面"""
        self._draw_background()
        self._draw_grid_lines()

        # ---- 绘制静态元素 (地板、墙壁、目标点) ----
        for r in range(self.game.height):
            for c in range(self.game.width):
                pos = (r, c)
                if pos in self.game.walls:
                    self._draw_wall(r, c)
                else:
                    self._draw_floor(r, c)
                    if pos in self.game.goals:
                        self._draw_goal(r, c)

        # ---- 绘制动态元素 (箱子、玩家) ----
        # 箱子
        for (br, bc) in self.game.boxes:
            on_goal = (br, bc) in self.game.goals
            self._draw_box(br, bc, on_goal)

        # 玩家
        pr, pc = self.game.player
        on_goal = (pr, pc) in self.game.goals
        self._draw_player(pr, pc, on_goal)

        # ---- 绘制信息栏 ----
        self._draw_info_bar()

    def _draw_info_bar(self):
        """绘制底部信息栏"""
        info_y = self.padding + self.grid_height + 5

        # 背景
        info_rect = pygame.Rect(
            self.padding, info_y,
            self.grid_width, self.info_height - 5
        )
        pygame.draw.rect(self.screen, COLORS['info_bg'], info_rect)

        # 走势信息
        stats = self.game.get_stats()
        info_lines = [
            f"步数: {stats['steps']}  |  推箱: {stats['pushes']}  |  "
            f"进度: {stats['boxes_done']}/{stats['boxes_total']}",
            f"关卡: {self.game.title}",
        ]

        for i, line in enumerate(info_lines):
            text_surf = self.font_small.render(line, True, COLORS['text'])
            self.screen.blit(text_surf, (self.padding + 10, info_y + 5 + i * 20))

        # 操作提示
        if not self.auto_playing:
            hints = "方向键/WASD 移动 | 退格 撤销 | 空格 自动演示 | Esc 退出"
        else:
            hints = "自动演示中... 按空格暂停"
        hint_surf = self.font_small.render(hints, True, COLORS['text_dim'])
        hint_x = self.padding + self.grid_width - hint_surf.get_width() - 10
        self.screen.blit(hint_surf, (hint_x, info_y + 5))

        # 通关提示
        if self.level_completed:
            self._draw_completion_overlay()

    def _draw_completion_overlay(self):
        """绘制通关提示覆盖层"""
        overlay = pygame.Surface((self.grid_width, self.grid_height))
        overlay.set_alpha(180)
        overlay.fill(COLORS['success_bg'])
        self.screen.blit(overlay, (self.padding, self.padding))

        text = self.font_large.render("🎉 通关成功！", True, COLORS['highlight'])
        text_rect = text.get_rect(center=(
            self.padding + self.grid_width // 2,
            self.padding + self.grid_height // 2 - 20
        ))
        self.screen.blit(text, text_rect)

        steps_text = self.font.render(
            f"总步数: {self.game.step_count}  推箱: {self.game.push_count}",
            True, COLORS['text']
        )
        steps_rect = steps_text.get_rect(center=(
            self.padding + self.grid_width // 2,
            self.padding + self.grid_height // 2 + 20
        ))
        self.screen.blit(steps_text, steps_rect)

    # ============================================================
    # 事件处理
    # ============================================================

    def handle_event(self, event):
        """处理 Pygame 事件"""
        if event.type == pygame.QUIT:
            self.running = False

        elif event.type == pygame.KEYDOWN:
            self._handle_keydown(event.key)

        elif event.type == pygame.VIDEORESIZE:
            # 窗口大小改变时重新计算 cell_size
            self.screen = pygame.display.set_mode(
                (event.w, event.h), pygame.RESIZABLE
            )

    def _handle_keydown(self, key):
        """处理键盘按键"""
        # 方向键 / WASD → 移动
        key_map = {
            pygame.K_UP: 'U', pygame.K_w: 'U',
            pygame.K_DOWN: 'D', pygame.K_s: 'D',
            pygame.K_LEFT: 'L', pygame.K_a: 'L',
            pygame.K_RIGHT: 'R', pygame.K_d: 'R',
        }

        if key in key_map:
            if not self.auto_playing and not self.level_completed:
                direction = key_map[key]
                self.game.move(direction)
                if self.game.is_solved():
                    self.level_completed = True
                    self.completion_time = time.time()

        # 退格 → 撤销
        elif key == pygame.K_BACKSPACE:
            if not self.auto_playing and self.game.move_history:
                self._undo_move()

        # 空格 → 自动演示
        elif key == pygame.K_SPACE:
            if self.auto_playing:
                self.auto_playing = False
            elif self.auto_solution:
                self._start_auto_demo()

        # Escape → 退出
        elif key == pygame.K_ESCAPE:
            self.running = False

        # R → 重置
        elif key == pygame.K_r:
            self.game.reset()
            self.level_completed = False
            self.auto_playing = False
            self.auto_index = 0

    def _undo_move(self):
        """撤销上一步移动"""
        if not self.game.move_history:
            return
        # 通过回溯状态栈来撤销（简化实现：重置后重放到倒数第二步）
        # 保存当前解法的前 n-1 步
        history = self.game.move_history[:-1]
        self.game.reset()
        for direction in history:
            self.game.move(direction)

    # ============================================================
    # 自动演示
    # ============================================================

    def set_solution(self, solution_str):
        """设置解法序列，供自动演示使用"""
        self.auto_solution = solution_str

    def _start_auto_demo(self):
        """开始自动演示"""
        self.game.reset()
        self.level_completed = False
        self.auto_index = 0
        self.auto_playing = True
        self.auto_timer = 0

    def _update_auto_demo(self, dt):
        """更新自动演示"""
        if not self.auto_playing:
            return
        if self.auto_index >= len(self.auto_solution):
            self.auto_playing = False
            if self.game.is_solved():
                self.level_completed = True
            return

        self.auto_timer += dt
        if self.auto_timer >= ANIMATION_SPEED:
            self.auto_timer -= ANIMATION_SPEED
            ch = self.auto_solution[self.auto_index]
            direction = ch.upper()
            if direction in DIRECTION_DELTAS:
                self.game.move(direction)
            self.auto_index += 1

            if self.game.is_solved():
                self.level_completed = True

    # ============================================================
    # 主循环
    # ============================================================

    def run(self):
        """
        进入主事件循环

        支持键盘控制和自动演示模式。
        按 Esc 或关闭窗口退出。
        """
        self.running = True
        while self.running:
            dt = self.clock.tick(60) / 1000.0  # 帧时间(秒), 限制60FPS

            # 处理事件
            for event in pygame.event.get():
                self.handle_event(event)

            # 更新自动演示
            if self.auto_playing:
                self._update_auto_demo(dt)

            # 渲染
            self.draw()
            pygame.display.flip()

        pygame.quit()

    def auto_demo(self, solution_str, speed=None):
        """
        自动演示完整解法

        Args:
            solution_str: 解法序列字符串
            speed: 每步间隔秒数 (默认 ANIMATION_SPEED)
        """
        global ANIMATION_SPEED
        if speed is not None:
            ANIMATION_SPEED = speed

        self.set_solution(solution_str)
        self._start_auto_demo()
        self.run()
