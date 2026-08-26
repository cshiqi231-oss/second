#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate roadshow pitch deck for 融电家居科技有限公司"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import os

# ── Constants ──
DARK_BG   = RGBColor(0x0A, 0x16, 0x28)   # deep navy
ACCENT    = RGBColor(0x00, 0xB4, 0xD8)   # cyan accent
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT     = RGBColor(0xCC, 0xDD, 0xEE)
GOLD      = RGBColor(0xFF, 0xD7, 0x00)
DARK_TEXT  = RGBColor(0x1A, 0x1A, 0x2E)
FONT_CN   = 'Microsoft YaHei'
FONT_EN   = 'Arial'
SLIDE_W   = Inches(13.333)
SLIDE_H   = Inches(7.5)

prs = Presentation()
prs.slide_width  = SLIDE_W
prs.slide_height = SLIDE_H

# ── Helpers ──
def add_blank_slide():
    layout = prs.slide_layouts[6]  # blank
    return prs.slides.add_slide(layout)

def set_bg(slide, color=DARK_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_accent_bar(slide, top=Inches(0), color=ACCENT):
    """Thin accent bar at top of slide."""
    bar = slide.shapes.add_shape(
        1,  # MSO_SHAPE.RECTANGLE
        Inches(0), top,
        SLIDE_W, Inches(0.06)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()
    return bar

def add_textbox(slide, left, top, width, height, text,
                font_size=Pt(18), color=WHITE, bold=False,
                align=PP_ALIGN.LEFT, font_name=FONT_CN):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = font_size
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = align
    return txBox

def add_bullet_list(slide, left, top, width, height, items,
                    font_size=Pt(16), color=LIGHT, bullet_char='●'):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"{bullet_char} {item}"
        p.font.size = font_size
        p.font.color.rgb = color
        p.font.name = FONT_CN
        p.space_after = Pt(8)
        p.line_spacing = Pt(24)
    return txBox

def add_section_title(slide, text, top=Inches(0.4)):
    add_textbox(slide, Inches(1), top, Inches(11), Inches(0.8), text,
                font_size=Pt(32), color=WHITE, bold=True, align=PP_ALIGN.LEFT)

def add_footer(slide, slide_num):
    add_textbox(slide, Inches(11.8), Inches(7.05), Inches(1.2), Inches(0.35),
                str(slide_num), font_size=Pt(10), color=LIGHT, align=PP_ALIGN.RIGHT)
    add_textbox(slide, Inches(0.5), Inches(7.05), Inches(3), Inches(0.35),
                '融电家居  |  商业计划书路演', font_size=Pt(9), color=LIGHT)

# ═══════════════════════════════════════════
# SLIDE 1 - TITLE
# ═══════════════════════════════════════════
slide = add_blank_slide()
set_bg(slide)

# Accent bar (thick)
bar = slide.shapes.add_shape(1, Inches(0), Inches(2.6), SLIDE_W, Inches(0.08))
bar.fill.solid(); bar.fill.fore_color.rgb = ACCENT; bar.line.fill.background()

add_textbox(slide, Inches(1.5), Inches(1.0), Inches(10), Inches(1.2),
            '融电家居科技有限公司', font_size=Pt(48), color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_textbox(slide, Inches(1.5), Inches(2.1), Inches(10), Inches(0.6),
            'RongDian Home Tech', font_size=Pt(20), color=LIGHT, align=PP_ALIGN.CENTER, font_name=FONT_EN)
add_textbox(slide, Inches(1.5), Inches(3.0), Inches(10), Inches(0.7),
            '与用电插座深度融合的家具', font_size=Pt(28), color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
add_textbox(slide, Inches(1.5), Inches(3.7), Inches(10), Inches(0.5),
            '" 家具即插座，空间即电源 "', font_size=Pt(18), color=LIGHT, align=PP_ALIGN.CENTER)

add_textbox(slide, Inches(1.5), Inches(5.5), Inches(10), Inches(0.4),
            '2026年5月  |  种子轮 / 天使轮融资', font_size=Pt(14), color=LIGHT, align=PP_ALIGN.CENTER)
add_textbox(slide, Inches(1.5), Inches(6.0), Inches(10), Inches(0.4),
            '保密材料 · 仅限授权投资者', font_size=Pt(11), color=LIGHT, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════
# SLIDE 2 - 市场痛点
# ═══════════════════════════════════════════
slide = add_blank_slide(); set_bg(slide); add_accent_bar(slide)
add_section_title(slide, '市场痛点')
add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.4),
            '现代家庭与办公环境的用电困境', font_size=Pt(18), color=ACCENT)

add_bullet_list(slide, Inches(1), Inches(2.0), Inches(5.5), Inches(4.5), [
    '平均每户 15+ 电子设备，墙插仅 6~8 个',
    '外露电线杂乱，破坏家居设计美感',
    '插线板占用桌面和地面宝贵空间',
    '儿童误触插座，安全隐患频发',
    '传统插座位置固定，无法适应灵活布局',
], font_size=Pt(18))

add_bullet_list(slide, Inches(7), Inches(2.0), Inches(5.5), Inches(4.5), [
    '86% 的家长担忧孩子触碰插座',
    '联合办公空间缺乏灵活工位供电方案',
    '精装房标配墙插无法满足多设备充电',
    '智能家居设备需要分布式常供电节点',
    '现有解决方案停留在"插线板+家具"拼接模式',
], font_size=Pt(18))

add_footer(slide, 2)

# ═══════════════════════════════════════════
# SLIDE 3 - 解决方案
# ═══════════════════════════════════════════
slide = add_blank_slide(); set_bg(slide); add_accent_bar(slide)
add_section_title(slide, '解决方案：家具即电源')
add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.4),
            '将电源模块无缝嵌入家具设计，让插座"消失"在家具之中', font_size=Pt(18), color=ACCENT)

add_bullet_list(slide, Inches(1), Inches(2.0), Inches(11), Inches(4.0), [
    '电源中控 + 分布式子模块架构：一根电源线入家具，内部总线分配电力',
    '隐藏式走线：所有线缆通过家具内部预置通道收纳，外部零外露',
    '模块化电源单元：独立可拆卸，支持后期升级（USB-A → USB-C，增加无线充电等）',
    '智能安全四重防护：过载自动断电 / 儿童锁 / 漏电保护 / 温度监控',
    'APP 远程控制：Wi-Fi/蓝牙连接，支持定时开关、用电统计、异常告警',
    '电源接口与家具表面齐平，不用时可旋转隐藏或盖板遮蔽',
], font_size=Pt(18))

add_footer(slide, 3)

# ═══════════════════════════════════════════
# SLIDE 4 - 产品线
# ═══════════════════════════════════════════
slide = add_blank_slide(); set_bg(slide); add_accent_bar(slide)
add_section_title(slide, '产品线展示')
add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.4),
            '四大核心产品系列，覆盖全屋用电场景', font_size=Pt(18), color=ACCENT)

# Four product cards using textboxes
cards = [
    ('智能电源桌', '桌面无线充电 + USB-C 100W 快充\n隐藏式 AC 插座 + 桌腿内置走线槽\n支持笔记本/平板/手机同时充电'),
    ('智能床头柜', '顶部无线充电区 + 双 USB 口\n侧面集成五孔插座\n柔光氛围夜灯'),
    ('模块化电视柜', '柜内走线管理系统\n可拆卸电源模块，后期可升级\n过载自动断电保护'),
    ('办公工作站', '升降桌 + 集成供电中控\n一个电源入口驱动整桌设备\n多工位供电管理'),
]
for i, (title, desc) in enumerate(cards):
    x = Inches(0.8 + i * 3.1)
    # Card bg
    card = slide.shapes.add_shape(1, x, Inches(2.0), Inches(2.8), Inches(4.0))
    card.fill.solid(); card.fill.fore_color.rgb = RGBColor(0x14, 0x22, 0x3A)
    card.line.fill.background()
    # Title
    add_textbox(slide, x + Inches(0.2), Inches(2.15), Inches(2.4), Inches(0.5),
                title, font_size=Pt(16), color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
    # Description
    add_textbox(slide, x + Inches(0.2), Inches(2.8), Inches(2.4), Inches(3.0),
                desc, font_size=Pt(12), color=LIGHT, align=PP_ALIGN.LEFT)

add_footer(slide, 4)

# ═══════════════════════════════════════════
# SLIDE 5 - 市场机会
# ═══════════════════════════════════════════
slide = add_blank_slide(); set_bg(slide); add_accent_bar(slide)
add_section_title(slide, '市场机会')
add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.4),
            '千亿级蓝海市场，等待定义新品类', font_size=Pt(18), color=ACCENT)

add_bullet_list(slide, Inches(1), Inches(2.0), Inches(5.5), Inches(2.5), [
    '智能家居市场：8,760 亿元（2025），年增 16.3%',
    '办公家具市场：1,800 亿元',
    '住宅精装修：年 320 万套',
], font_size=Pt(18))

add_bullet_list(slide, Inches(7), Inches(2.0), Inches(5.5), Inches(2.5), [
    '插座年销规模约 600 亿元',
    '智能家具年销规模约 200 亿元',
    '插座家具一体化：可触达 30-50 亿元',
], font_size=Pt(18))

add_textbox(slide, Inches(1), Inches(4.5), Inches(11), Inches(1.5),
            '市场状态：\n● 传统家具品牌（宜家、全友等）未涉及电源整合\n● 插座品牌（公牛、小米等）停留在独立产品形态\n● 目前市场上无同类深度整合产品 → 蓝海市场',
            font_size=Pt(16), color=GOLD)

add_footer(slide, 5)

# ═══════════════════════════════════════════
# SLIDE 6 - 商业模式
# ═══════════════════════════════════════════
slide = add_blank_slide(); set_bg(slide); add_accent_bar(slide)
add_section_title(slide, '商业模式')
add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.4),
            'B2C + B2B 双轮驱动，硬件 + 软件 + 服务多元收入', font_size=Pt(18), color=ACCENT)

add_bullet_list(slide, Inches(1), Inches(2.0), Inches(5.5), Inches(3.5), [
    'B2C 线上直销',
    '  天猫/京东旗舰店 + 抖音电商',
    '  微信小程序商城',
    'B2C 线下体验',
    '  一线城市核心商圈体验店（首年 2-3 家）',
    '  高端家居买手店 / 设计师集合店',
], font_size=Pt(16))

add_bullet_list(slide, Inches(7), Inches(2.0), Inches(5.5), Inches(3.5), [
    'B2B 批量配套',
    '  长租公寓精装（万科泊寓、龙湖冠寓）',
    '  联合办公空间工位供电',
    '  精装房开发商合作',
    '增值收入',
    '  独立电源模块零售升级',
    '  APP 高级用电报告服务',
], font_size=Pt(16))

add_textbox(slide, Inches(1), Inches(5.8), Inches(11), Inches(0.8),
            '定价区间：智能电源桌 3,999-6,999 元  |  智能床头柜 1,999-3,999 元  |  毛利率目标 55%-65%',
            font_size=Pt(14), color=GOLD, align=PP_ALIGN.CENTER)

add_footer(slide, 6)

# ═══════════════════════════════════════════
# SLIDE 7 - 竞争优势
# ═══════════════════════════════════════════
slide = add_blank_slide(); set_bg(slide); add_accent_bar(slide)
add_section_title(slide, '竞争优势')
add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.4),
            '五重壁垒构筑竞争护城河', font_size=Pt(18), color=ACCENT)

compet_advantages = [
    ('先发优势', '市场无同类深度整合产品，传统家具和插座厂商尚未跨界'),
    ('技术壁垒', '隐藏式走线结构专利 + 电源中控模块化架构软件著作权'),
    ('模块化架构', '电源单元独立可升级，延长产品生命周期，降低用户换新成本'),
    ('软件+硬件闭环', '对接米家、Apple HomeKit 智能家居平台，构建生态护城河'),
    ('跨界团队', '家具设计 + 消费电子双重背景，工业设计 + 电气工程融合能力'),
]
for i, (title, desc) in enumerate(compet_advantages):
    y = Inches(2.0 + i * 1.0)
    add_textbox(slide, Inches(1), y, Inches(1.8), Inches(0.5),
                title, font_size=Pt(18), color=ACCENT, bold=True)
    add_textbox(slide, Inches(3.0), y, Inches(9.5), Inches(0.8),
                desc, font_size=Pt(16), color=LIGHT)

add_footer(slide, 7)

# ═══════════════════════════════════════════
# SLIDE 8 - 营销策略
# ═══════════════════════════════════════════
slide = add_blank_slide(); set_bg(slide); add_accent_bar(slide)
add_section_title(slide, '营销策略')
add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.4),
            '全渠道营销体系，快速建立品牌认知', font_size=Pt(18), color=ACCENT)

add_bullet_list(slide, Inches(1), Inches(2.0), Inches(5.5), Inches(4.0), [
    '众筹首发：小米有品/京东众筹获取种子用户',
    '内容种草：抖音/小红书"桌面消失术"系列短视频',
    'KOL 合作：智能家居博主 + 室内设计师测评',
    '线下展会：CIFF 中国国际家具博览会参展',
    '设计师渠道：与室内设计工作室佣金合作',
], font_size=Pt(17))

add_bullet_list(slide, Inches(7), Inches(2.0), Inches(5.5), Inches(4.0), [
    '促销节点：618 / 双11 大促活动',
    '"以旧换新"：旧插线板折价回收抵扣',
    '口碑裂变：老带新双方各得 200 元优惠券',
    '上门安装 + 年度安全检测增值服务',
    '品牌故事营销："让插座消失在家具之中"',
], font_size=Pt(17))

add_footer(slide, 8)

# ═══════════════════════════════════════════
# SLIDE 9 - 核心团队
# ═══════════════════════════════════════════
slide = add_blank_slide(); set_bg(slide); add_accent_bar(slide)
add_section_title(slide, '核心团队')
add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.4),
            '跨界融合的精英团队', font_size=Pt(18), color=ACCENT)

team = [
    ('张三', 'CEO', '清华大学 MBA\n前小米生态链产品经理\n主导 3 款智能硬件从 0 到 1'),
    ('李四', 'CTO', '浙江大学电气工程硕士\n前公牛电器高级工程师\n拥有 6 项电源相关专利'),
    ('王五', 'CMO', '中国传媒大学广告学\n前小红书家居品类负责人\n操盘年 GMV 超 2 亿品类'),
    ('赵六', 'CFO', '中央财经大学会计学硕士\n前德勤审计经理\n服务多家消费电子上市公司'),
]
for i, (name, role, bio) in enumerate(team):
    x = Inches(0.8 + i * 3.1)
    # Card
    card = slide.shapes.add_shape(1, x, Inches(2.0), Inches(2.8), Inches(4.5))
    card.fill.solid(); card.fill.fore_color.rgb = RGBColor(0x14, 0x22, 0x3A)
    card.line.fill.background()
    # Role
    add_textbox(slide, x + Inches(0.2), Inches(2.15), Inches(2.4), Inches(0.4),
                role, font_size=Pt(14), color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
    # Name
    add_textbox(slide, x + Inches(0.2), Inches(2.55), Inches(2.4), Inches(0.5),
                name, font_size=Pt(22), color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    # Bio
    add_textbox(slide, x + Inches(0.2), Inches(3.3), Inches(2.4), Inches(3.0),
                bio, font_size=Pt(12), color=LIGHT, align=PP_ALIGN.CENTER)

add_footer(slide, 9)

# ═══════════════════════════════════════════
# SLIDE 10 - 财务预测
# ═══════════════════════════════════════════
slide = add_blank_slide(); set_bg(slide); add_accent_bar(slide)
add_section_title(slide, '财务预测')
add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.4),
            '稳健增长，第三年实现盈利爆发', font_size=Pt(18), color=ACCENT)

# Table-like layout
headers = ['指标', '第 1 年', '第 2 年', '第 3 年']
col_widths = [Inches(3.5), Inches(2.5), Inches(2.5), Inches(2.5)]
start_x = Inches(1)
row_data = [
    ['智能电源桌销量（台）', '1,500', '5,000', '12,000'],
    ['智能床头柜销量（台）', '2,000', '6,000', '15,000'],
    ['总营收（万元）', '900', '3,200', '8,400'],
    ['毛利润（万元）', '450', '1,700', '4,600'],
    ['净利润（万元）', '-20', '650', '2,600'],
]

# Header row
for j, h in enumerate(headers):
    x = start_x + sum(cw for cw in col_widths[:j])
    add_textbox(slide, x, Inches(2.0), col_widths[j], Inches(0.5),
                h, font_size=Pt(16), color=ACCENT, bold=True, align=PP_ALIGN.CENTER)

# Divider line
div = slide.shapes.add_shape(1, Inches(1), Inches(2.55), Inches(11.5), Inches(0.02))
div.fill.solid(); div.fill.fore_color.rgb = ACCENT; div.line.fill.background()

# Data rows
for i, row in enumerate(row_data):
    y = Inches(2.7 + i * 0.55)
    for j, cell in enumerate(row):
        x = start_x + sum(cw for cw in col_widths[:j])
        c = WHITE if j == 0 else LIGHT
        add_textbox(slide, x, y, col_widths[j], Inches(0.45),
                    cell, font_size=Pt(15), color=c, bold=(j==0), align=PP_ALIGN.CENTER)

# Bottom highlights
add_textbox(slide, Inches(1), Inches(5.6), Inches(11), Inches(0.4),
            '预计 18 个月实现盈亏平衡  |  毛利率 55%-65%  |  第三年净利率超 30%',
            font_size=Pt(16), color=GOLD, align=PP_ALIGN.CENTER)

add_footer(slide, 10)

# ═══════════════════════════════════════════
# SLIDE 11 - 融资需求
# ═══════════════════════════════════════════
slide = add_blank_slide(); set_bg(slide); add_accent_bar(slide)
add_section_title(slide, '融资需求')
add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.4),
            '种子轮融资，用于产品研发与市场验证', font_size=Pt(18), color=ACCENT)

# Left column - funding details
add_bullet_list(slide, Inches(1), Inches(2.0), Inches(5.5), Inches(2.5), [
    '融资额度：300 万元（种子轮）',
    '资金构成：团队自筹 100 万 + 外部融资 200 万',
    '出让股权：10% - 15%',
    '投后估值：1,300 - 2,000 万元',
], font_size=Pt(18))

# Right column - use of funds
add_textbox(slide, Inches(7), Inches(2.0), Inches(5.5), Inches(0.5),
            '资金使用计划', font_size=Pt(20), color=ACCENT, bold=True)

funds = [
    ('产品研发与模具开发', '120 万', '40%'),
    ('首批量产（1,000 件）', '80 万', '27%'),
    ('营销推广与渠道建设', '50 万', '17%'),
    ('团队建设与日常运营', '30 万', '10%'),
    ('专利与认证费用', '20 万', '6%'),
]
for i, (item, amount, pct) in enumerate(funds):
    y = Inches(2.6 + i * 0.5)
    add_textbox(slide, Inches(7), y, Inches(3.5), Inches(0.4),
                item, font_size=Pt(14), color=LIGHT)
    add_textbox(slide, Inches(10.5), y, Inches(1.2), Inches(0.4),
                amount, font_size=Pt(14), color=GOLD, bold=True, align=PP_ALIGN.RIGHT)

# Exit strategy
add_textbox(slide, Inches(1), Inches(5.2), Inches(11), Inches(0.4),
            '退出方式', font_size=Pt(20), color=ACCENT, bold=True)
add_bullet_list(slide, Inches(1), Inches(5.6), Inches(11), Inches(1.5), [
    '战略收购（最可能）：小米生态链 / 宜家 / 美的等',
    '后续轮次股权转让：A / B 轮融资时早期投资者部分退出',
    'IPO（长期）：科创板或北交所上市',
], font_size=Pt(14))

add_footer(slide, 11)

# ═══════════════════════════════════════════
# SLIDE 12 - 里程碑 & 致谢
# ═══════════════════════════════════════════
slide = add_blank_slide(); set_bg(slide); add_accent_bar(slide)
add_section_title(slide, '发展里程碑')
add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.4),
            '清晰的执行路线图', font_size=Pt(18), color=ACCENT)

milestones = [
    ('2026 Q3', '完成种子轮融资\n工程样机完成'),
    ('2026 Q4', '模具开发完成\n首批 100 台试产'),
    ('2027 Q1', '通过 3C 认证\n众筹上线'),
    ('2027 Q2', '首批量产交付\n天猫旗舰店开业'),
    ('2027 Q3', '首家体验店\n（上海）'),
    ('2027 Q4', 'A 轮融资完成\n月销突破 500 台'),
]
for i, (time, desc) in enumerate(milestones):
    x = Inches(0.5 + i * 2.1)
    # Timeline dot
    dot = slide.shapes.add_shape(
        9,  # oval
        x + Inches(0.8), Inches(2.2), Inches(0.15), Inches(0.15)
    )
    dot.fill.solid(); dot.fill.fore_color.rgb = ACCENT; dot.line.fill.background()
    # Time
    add_textbox(slide, x, Inches(2.5), Inches(1.8), Inches(0.4),
                time, font_size=Pt(14), color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
    # Description
    add_textbox(slide, x, Inches(2.9), Inches(1.8), Inches(1.2),
                desc, font_size=Pt(12), color=LIGHT, align=PP_ALIGN.CENTER)

# Thank you section
add_textbox(slide, Inches(1.5), Inches(5.0), Inches(10), Inches(1.0),
            '融电家居，让插座消失在家具之中。', font_size=Pt(28), color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_textbox(slide, Inches(1.5), Inches(5.8), Inches(10), Inches(0.5),
            '联系方式：[商业计划书附页]', font_size=Pt(14), color=LIGHT, align=PP_ALIGN.CENTER)
add_textbox(slide, Inches(1.5), Inches(6.3), Inches(10), Inches(0.5),
            '谢谢！', font_size=Pt(36), color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
add_textbox(slide, Inches(1.5), Inches(6.8), Inches(10), Inches(0.4),
            'THANK YOU', font_size=Pt(16), color=LIGHT, align=PP_ALIGN.CENTER, font_name=FONT_EN)

add_footer(slide, 12)

# ── Save ──
output_path = r'E:\aiworkspace\pitch_deck.pptx'
prs.save(output_path)
file_size = os.path.getsize(output_path)
print(f'Pitch deck saved: {output_path}')
print(f'Slides: {len(prs.slides)}')
print(f'File size: {file_size:,} bytes')
print('Done!')
