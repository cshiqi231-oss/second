# -*- coding: utf-8 -*-
"""
推箱子 (Sokoban) 关卡数据模块
=============================
数据结构课程设计 — 题目二

数据来源: sokoban.cn
  - 基础关卡: box_it 关卡集
  - 进阶关卡: zodiac 十二生肖 (from USokoban)
  - 进阶关卡: bestof2013 2013精选

XSB 格式说明:
  '#' = 墙壁    '$' = 箱子    '.' = 目标点
  '@' = 玩家    '*' = 箱子在目标上    '+' = 玩家在目标上
  '-' = 地板 (或空格)
"""

# ============================================================
# XSB 解析器
# ============================================================

def parse_xsb(text):
    """
    解析 XSB 格式关卡文本

    处理流程:
      1. 过滤注释行 (以 ';' 开头) 和空行
      2. 空格和 '_' 统一转换为 '-'
      3. 计算地图尺寸 (宽 = 最长行长度)
      4. 短行用 '-' 补齐
      5. 提取玩家、箱子、目标点位置

    Args:
        text: XSB 格式字符串

    Returns:
        dict 或 None
    """
    lines = []
    for line in text.strip().split('\n'):
        stripped = line.rstrip()
        if (stripped.startswith(';') or
            stripped.startswith('Title:') or
            stripped.startswith('Author:') or
            stripped == ''):
            continue
        lines.append(stripped)

    if not lines:
        return None

    # 空格和 '_' → '-'
    lines = [line.replace(' ', '-').replace('_', '-') for line in lines]

    height = len(lines)
    width = max(len(line) for line in lines)

    grid = []
    for line in lines:
        padded = line.ljust(width, '-')
        grid.append(list(padded))

    player = None
    boxes = []
    goals = []

    for r in range(height):
        for c in range(width):
            ch = grid[r][c]
            if ch == '@':
                player = (r, c)
            elif ch == '+':
                player = (r, c)
                goals.append((r, c))
            elif ch == '$':
                boxes.append((r, c))
            elif ch == '*':
                boxes.append((r, c))
                goals.append((r, c))
            elif ch == '.':
                goals.append((r, c))

    return {
        'map': grid,
        'player': player,
        'boxes': boxes,
        'goals': goals,
        'height': height,
        'width': width,
    }


# ============================================================
# 基础关卡 — box_it (sokoban.cn)
# ============================================================

BOX_IT_LEVELS = [
    {
        "title": "Box It #1 — 入门",
        "author": "Thinking Rabbit / sokoban.cn",
        "source": "https://sokoban.cn/utility/levelset.php?set=box_it",
        "map": [
            "----#####----------",
            "----#---#----------",
            "----#$--#----------",
            "--###--$##---------",
            "--#--$-$-#---------",
            "###-#-##-#---######",
            "#---#-##-#####--..#",
            "#-$--$----------..#",
            "#####-###-#@##--..#",
            "----#-----#########",
            "----#######--------",
        ]
    },
    {
        "title": "Box It #2 — 双箱",
        "author": "Thinking Rabbit / sokoban.cn",
        "source": "https://sokoban.cn/utility/levelset.php?set=box_it",
        "map": [
            "######",
            "#----#",
            "#-#@-#",
            "#-$*-#",
            "#-.*-#",
            "#----#",
            "######",
        ]
    },
    {
        "title": "Box It #3 — 三箱入门",
        "author": "Thinking Rabbit / sokoban.cn",
        "source": "https://sokoban.cn/utility/levelset.php?set=box_it",
        "map": [
            "  ####",
            "###  ####",
            "#     $ #",
            "# #  #$ #",
            "# . .#@ #",
            "#########",
        ]
    },
    {
        "title": "Box It #4 — 通路推箱",
        "author": "Thinking Rabbit / sokoban.cn",
        "source": "https://sokoban.cn/utility/levelset.php?set=box_it",
        "map": [
            "#####",
            "#.  ##",
            "#@$$ #",
            "##   #",
            " ##  #",
            "  ##.#",
            "   ###",
        ]
    },
    {
        "title": "Box It #5 — 对称布局",
        "author": "Thinking Rabbit / sokoban.cn",
        "source": "https://sokoban.cn/utility/levelset.php?set=box_it",
        "map": [
            "  #####",
            "###   #",
            "# .#$ #",
            "## $. #",
            " # .$ #",
            " # @###",
            " #  #",
            " ####",
        ]
    },
    {
        "title": "Box It #6 — 经典四箱",
        "author": "Thinking Rabbit / sokoban.cn",
        "source": "https://sokoban.cn/utility/levelset.php?set=box_it",
        "map": [
            "  ####  ",
            "  #  ####",
            "### $ $ #",
            "#  $ $ #",
            "# #. .##",
            "#  . . #",
            "#  #@# #",
            "########",
        ]
    },
]


# ============================================================
# 进阶关卡 — zodiac 十二生肖 (sokoban.cn)
# 数据来源: USokoban distribution (usokoban-0.0.14)
# ============================================================

ZODIAC_LEVELS = [
    # ---- 申猴 (Monkey) ----
    {
        "title": "十二生肖·申猴",
        "author": "随风而逝 + gyigw + stopheart",
        "source": "https://sokoban.cn/utility/levelset.php?set=zodiac",
        "map": [
            "-------#######------###",
            "------#-------#-----#-#",
            "-----#--##-##--####-#-#",
            "----#--#-----#-----##-#",
            "####--#-*-*-*-####--#--",
            "#@-#-#--.*$*.--#--#-##-",
            "#-*--#--*-*-*--##-#*-#-",
            "##-###-*-*-*-*-#--#.-#-",
            "-#---#---*-*---####--#-",
            "-###--#-*$.$*-#----$-#-",
            "---##--#-----#--###-*#-",
            "----#---##*##--#####-#-",
            "----#-#-$-$.--#---#--#-",
            "----#-###---###-$---##-",
            "---##-*-###.#--***-##--",
            "--#---*----.--#--*--#--",
            "--#--*#*#-##-*-*-**-#--",
            "--#-*---*--#**--*---#--",
            "--#-**.**-##-#-*-*-#---",
            "--#-*---*--#-#*-*-#----",
            "--#--*-*#-##-#---#-----",
            "--#-$-*----#-#-*##-----",
            "---##-*-####-#--#-#----",
            "----##---------#---#---",
            "-----##########--------",
            "------##----##---------",
        ]
    },
    # ---- 酉鸡 (Rooster) ----
    {
        "title": "十二生肖·酉鸡",
        "author": "随风而逝 + stopheart + gyigw",
        "source": "https://sokoban.cn/utility/levelset.php?set=zodiac",
        "map": [
            "-----#---------------------##--",
            "----#------#######----------##-",
            "----###---##-----##---#########",
            "---#####-##--$$-*######--*--#-#",
            "--#----###-$-#..-*------$---#--",
            "-#--#--##--#-$*#*#-#.#*#*#-##--",
            "###-*-*#--*--#-$-#.*--*--*-#---",
            "--##-$-*-*-.-*-#.*--*--*---#---",
            "----##.#--####---#-#*#*.####---",
            "-----#---#----#$.#-#----#------",
            "-----##-#-*-*-#--@*##$###------",
            "------#-*--*-*-###-----##------",
            "-------##---#-*----#---##------",
            "--------##-*----#######--------",
            "---------#--*-#####-###--------",
            "----------#####---###----------",
            "----------#-#-#--#-#-#---------",
        ]
    },
    # ---- 戌狗 (Dog) ----
    {
        "title": "十二生肖·戌狗",
        "author": "随风而逝 + shamying + stopheart",
        "source": "https://sokoban.cn/utility/levelset.php?set=zodiac",
        "map": [
            "##-----------------------#######",
            "######------#######------#-----#",
            "-#---########...##########-.$--#",
            "-#-$----$---#-.----.------***$##",
            "-###$.#---#-#-*-***-*****$-.$@#-",
            "--##-.##-##-#-*-*-*-*---*--####-",
            "--##$.##--*****-*-*-*---*-#-----",
            "---#-.##-*--$-*-*-*-*****-#-##--",
            "-###$*.#-*----*-*-*-----*-###---",
            "-#.....#-******-***-*****-#-----",
            "-#-*.*-#-----######------##-----",
            "-#--######-###---##-###-$#------",
            "-#-$#----#--###--#--#-#--##-----",
            "-#--###--#--$-#--#-$#-#---#-----",
            "-#$-$-##-#----#--#--#-#####-----",
            "-#---$-#-######--#-$##----------",
            "-###---#---------#---#----------",
            "---#####---------#####----------",
        ]
    },
    # ---- 亥猪 (Pig) ----
    {
        "title": "十二生肖·亥猪",
        "author": "随风而逝",
        "source": "https://sokoban.cn/utility/levelset.php?set=zodiac",
        "map": [
            "----######------------------",
            "--###----#################-#",
            "--#-#-***$--------$--.---#-#",
            "#####----*-######-##-#---#-#",
            "#####---**-#@-*.-$-#-###*###",
            "####-******#-#-----#-##-.#--",
            "--##-*---*-#*-######-##--#--",
            "-###-*---*-.-----*.-$-#--###",
            "-###-*****-#-####-----#-$--#",
            "--##---*-----#--#######--#-#",
            "---###-.-###$----------##--#",
            "-----#####-#--########----##",
            "-----------####------######-",
        ]
    },
]


# ============================================================
# 进阶关卡 — bestof2013 2013精选 (sokoban.cn)
# 选取 2013 年优秀关卡中适合自动求解的中等难度关卡
# ============================================================

BEST_OF_2013_LEVELS = []  # 2013精选关卡过于复杂，仅通过GUI手动模式体验


# ============================================================
# 关卡集汇总
# ============================================================

def get_all_levels():
    """获取所有关卡"""
    all_levels = []
    all_levels.extend(BOX_IT_LEVELS)
    all_levels.extend(ZODIAC_LEVELS)
    all_levels.extend(BEST_OF_2013_LEVELS)
    return all_levels


def get_levels_by_category(category):
    """按类别获取关卡"""
    category_map = {
        'basic': BOX_IT_LEVELS,
        'zodiac': ZODIAC_LEVELS,
        'bestof2013': BEST_OF_2013_LEVELS,
        'all': get_all_levels(),
    }
    return category_map.get(category, get_all_levels())


def get_level(idx, category='all'):
    """获取指定索引的关卡"""
    levels = get_levels_by_category(category)
    if 0 <= idx < len(levels):
        return levels[idx]
    return None


def get_level_count(category='all'):
    """获取关卡数量"""
    return len(get_levels_by_category(category))


def print_level_info(level_data, idx=None):
    """打印关卡基本信息"""
    prefix = f"[{idx}] " if idx is not None else ""
    parsed = parse_xsb('\n'.join(level_data['map']))
    if parsed and parsed['player']:
        boxes = len(parsed['boxes'])
        goals = len(parsed['goals'])
        size = f"{parsed['width']}x{parsed['height']}"
        print(f"{prefix}{level_data['title']:<30} {size:<10} "
              f"箱:{boxes} 目标:{goals}")
    else:
        print(f"{prefix}{level_data['title']:<30} (解析失败)")
