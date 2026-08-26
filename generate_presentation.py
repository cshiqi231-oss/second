#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate academic research PPT -- minimal text, ASCII-safe symbols."""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# ── Colors ──
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
NAVY    = RGBColor(0x1B, 0x2A, 0x4A)
BLUE    = RGBColor(0x2C, 0x6F, 0xAC)
BODY    = RGBColor(0x33, 0x33, 0x33)
GRAY    = RGBColor(0x88, 0x99, 0xAA)
LGRAY   = RGBColor(0xCC, 0xCC, 0xCC)
BG      = RGBColor(0xFA, 0xFA, 0xFC)
CARD    = RGBColor(0xF0, 0xF4, 0xF8)
SW = Inches(13.333); SH = Inches(7.5)

prs = Presentation()
prs.slide_width = SW; prs.slide_height = SH

def blank(): return prs.slides.add_slide(prs.slide_layouts[6])
def bg(s, c=BG): s.background.fill.solid(); s.background.fill.fore_color.rgb = c
def bar(s):
    b = s.shapes.add_shape(1, Inches(0), Inches(0), SW, Inches(0.05))
    b.fill.solid(); b.fill.fore_color.rgb = BLUE; b.line.fill.background()
def hline(s, l, t, w, c=LGRAY, h=Inches(0.01)):
    b = s.shapes.add_shape(1, l, t, w, h)
    b.fill.solid(); b.fill.fore_color.rgb = c; b.line.fill.background()

def tb(s, l, t, w, h, txt, sz=Pt(18), c=BODY, b=False, a=PP_ALIGN.LEFT, fn='Arial'):
    bx = s.shapes.add_textbox(l, t, w, h); tf = bx.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = txt; p.font.size = sz; p.font.color.rgb = c
    p.font.bold = b; p.font.name = fn; p.alignment = a; return bx

def ml(s, l, t, w, h, lines, sz=Pt(18), c=BODY, ls=Pt(28)):
    """lines = list of (text, bold, size) or str"""
    bx = s.shapes.add_textbox(l, t, w, h); tf = bx.text_frame; tf.word_wrap = True
    for i, ln in enumerate(lines):
        txt, bl, si = (ln, False, sz) if isinstance(ln, str) else (ln[0], ln[1] if len(ln)>1 else False, ln[2] if len(ln)>2 else sz)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = txt; p.font.size = si; p.font.color.rgb = c; p.font.bold = bl
        p.font.name = 'Arial'; p.space_after = Pt(4); p.line_spacing = ls
    return bx

def bul(s, l, t, w, h, items, sz=Pt(18), c=BODY):
    bx = s.shapes.add_textbox(l, t, w, h); tf = bx.text_frame; tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = it; p.font.size = sz; p.font.color.rgb = c; p.font.name = 'Arial'
        p.space_after = Pt(6); p.line_spacing = Pt(28)
    return bx

def sec(s, txt): tb(s, Inches(0.8), Inches(0.18), Inches(6), Inches(0.4), txt, Pt(13), BLUE, True)
def tit(s, txt): tb(s, Inches(0.8), Inches(0.6), Inches(12), Inches(0.7), txt, Pt(30), NAVY, True)
def ftr(s, n):
    tb(s, Inches(0.6), Inches(7.05), Inches(5), Inches(0.3), 'College English IV | Class 6 | Lunar Glow', Pt(9), GRAY)
    tb(s, Inches(12.2), Inches(7.05), Inches(0.8), Inches(0.3), str(n), Pt(10), GRAY, a=PP_ALIGN.RIGHT)

# ════════════════ SLIDE 1: TITLE ════════════════
s = blank(); bg(s, WHITE)
b = s.shapes.add_shape(1, Inches(0), Inches(0), SW, Inches(0.08))
b.fill.solid(); b.fill.fore_color.rgb = BLUE; b.line.fill.background()
b2 = s.shapes.add_shape(1, Inches(0), Inches(7.42), SW, Inches(0.08))
b2.fill.solid(); b2.fill.fore_color.rgb = BLUE; b2.line.fill.background()
tb(s, Inches(1.2), Inches(1.4), Inches(11), Inches(1.4),
   'The Influence of Classroom Seating Position\non Undergraduate Attention Distraction',
   Pt(38), NAVY, True, PP_ALIGN.CENTER)
hline(s, Inches(4), Inches(2.95), Inches(5.333), BLUE, Inches(0.03))
tb(s, Inches(1.2), Inches(3.2), Inches(11), Inches(0.5),
   'A Questionnaire-Based Statistical Analysis', Pt(22), BLUE, a=PP_ALIGN.CENTER)
tb(s, Inches(1.2), Inches(4.1), Inches(11), Inches(0.5),
   'Jiexuan Ren \u4efb\u6770\u8f69  |  Hangxu Song \u5b8b\u822a\u65ed  |  Quanyuanxi Chen \u9648\u5168\u8fdc\u516e  |  Tingyu Liu \u5218\u5ef7\u7389',
   Pt(16), BODY, a=PP_ALIGN.CENTER)
tb(s, Inches(1.2), Inches(5.3), Inches(11), Inches(0.4),
   'Group: Lunar Glow  |  College English IV  |  Class 6', Pt(14), GRAY, a=PP_ALIGN.CENTER)
tb(s, Inches(1.2), Inches(5.9), Inches(11), Inches(0.4), 'June 2026', Pt(14), GRAY, a=PP_ALIGN.CENTER)

# ════════════════ SLIDE 2: BACKGROUND ════════════════
s = blank(); bg(s); bar(s); sec(s, 'INTRODUCTION'); tit(s, 'Research Background')
bul(s, Inches(1.0), Inches(1.8), Inches(11.5), Inches(4.5), [
    'Common belief: front-row students are more attentive, back-row students get distracted',
    'Limited quantitative research -- especially in Chinese university lecture halls (100+ students)',
    'Most studies focus on grades or participation, not direct attention measures',
    'This study: self-designed questionnaire to fill the gap',
], Pt(20))
ftr(s, 2)

# ════════════════ SLIDE 3: RESEARCH QUESTIONS ════════════════
s = blank(); bg(s); bar(s); sec(s, 'INTRODUCTION'); tit(s, 'Research Questions')
rqs = [
    ('RQ1', 'Is there a significant relationship between seat position (distance, lateral angle) and self-reported attention distraction?'),
    ('RQ2', 'Do seat characteristics predict distraction when controlling for covariates (course interest, peer behavior)?'),
    ('RQ3', 'Does perceived influence of seat position mediate the seat-distraction relationship?'),
]
for i, (lb, desc) in enumerate(rqs):
    y = Inches(1.8 + i * 1.6)
    c = s.shapes.add_shape(1, Inches(1.0), y, Inches(11.3), Inches(1.3))
    c.fill.solid(); c.fill.fore_color.rgb = CARD; c.line.fill.background()
    tb(s, Inches(1.3), y + Inches(0.15), Inches(0.8), Inches(0.5), lb, Pt(22), BLUE, True)
    tb(s, Inches(2.2), y + Inches(0.2), Inches(9.8), Inches(0.9), desc, Pt(17), BODY)
ftr(s, 3)

# ════════════════ SLIDE 4: LIT REVIEW - SEATING ════════════════
s = blank(); bg(s); bar(s); sec(s, 'LITERATURE REVIEW'); tit(s, 'Seating Position & Academic Outcomes')
bul(s, Inches(1.0), Inches(1.7), Inches(11.5), Inches(4.0), [
    'Levine et al. (1980), Stires (1980): Front-center students participate more, earn higher grades',
    'Benedict & Hoag (2004): Confirmed pattern in large economics lectures',
    'Shernoff et al. (2017): Front-row students show higher behavioral engagement',
    'Will, Bischof & Kingstone (2020): N = 1,364 -- seating distance predicts exam scores',
    'Losonczy-Marshall & Marshall (2013): Front-sitting students more academically motivated',
], Pt(17))
tb(s, Inches(1.0), Inches(5.9), Inches(11.3), Inches(0.7),
   'Debate: Environment vs. self-selection -- do good seats make good students, or do good students choose good seats?',
   Pt(15), BLUE)
ftr(s, 4)

# ════════════════ SLIDE 5: LIT REVIEW - ATTENTION ════════════════
s = blank(); bg(s); bar(s); sec(s, 'LITERATURE REVIEW'); tit(s, 'Attention & Distraction in Classrooms')
bul(s, Inches(1.0), Inches(1.7), Inches(11.5), Inches(4.0), [
    'Wilson & Korn (2007): Attention declines significantly after 10-15 minutes of lecture',
    'Bunce et al. (2010): Students report attention lapses every 3-4 minutes in 50-min class',
    'Smallwood & Schooler (2015): Mind-wandering occupies 30-50% of waking hours',
    'Wammes et al. (2019): Media multitasking & mind wandering are prevalent disengagement forms',
    'Kane et al. (2021): Individual differences in task-unrelated thought (N = 851)',
], Pt(17))
tb(s, Inches(1.0), Inches(5.9), Inches(11.3), Inches(0.7),
   'Research gap: Few studies directly link physical seat location to quantitative distraction measures',
   Pt(15), BLUE)
ftr(s, 5)

# ════════════════ SLIDE 6: METHOD - PARTICIPANTS ════════════════
s = blank(); bg(s); bar(s); sec(s, 'METHOD'); tit(s, 'Participants & Data Collection')
# Left
tb(s, Inches(1.0), Inches(1.6), Inches(5.5), Inches(0.4), 'Participants', Pt(22), BLUE, True)
bul(s, Inches(1.0), Inches(2.2), Inches(5.5), Inches(2.8), [
    'N = 45 (33 male, 12 female)',
    'Freshmen through graduate students',
    'Multiple Chinese universities',
    'Convenience sampling (WeChat/QQ)',
], Pt(17))
# Right
tb(s, Inches(7.3), Inches(1.6), Inches(5.5), Inches(0.4), 'Procedure', Pt(22), BLUE, True)
bul(s, Inches(7.3), Inches(2.2), Inches(5.5), Inches(2.8), [
    'Online questionnaire via Wenjuanxing platform',
    'Data collected: May 13-15, 2026 (3 days)',
    '20 items in 5 sections -- demographics, seating, reasons, distraction, covariates',
    'Voluntary & anonymous participation',
], Pt(17))
ftr(s, 6)

# ════════════════ SLIDE 7: METHOD - MEASURES ════════════════
s = blank(); bg(s); bar(s); sec(s, 'METHOD'); tit(s, 'Measures & Analytical Approach')
# Left
tb(s, Inches(1.0), Inches(1.6), Inches(5.5), Inches(0.4), 'Key Variables', Pt(22), BLUE, True)
ml(s, Inches(1.0), Inches(2.2), Inches(5.5), Inches(4.0), [
    ('Independent:', True, Pt(16)),
    ('  Seat Distance (1=Front, 3=Back); Lateral Position (1=Center, 3=Edge)', False, Pt(14)),
    ('  Seat Composite = Distance + Lateral (2=Best, 6=Worst)', False, Pt(14)),
    ('', False, Pt(6)),
    ('Dependent:', True, Pt(16)),
    ('  Attention Distraction: 1=<1min / 2=1-5 / 3=6-15 / 4=16-30 / 5=>30min', False, Pt(14)),
    ('', False, Pt(6)),
    ('Covariates:', True, Pt(16)),
    ('  Course interest, peer slacking, teacher mobility, distraction factors', False, Pt(14)),
], Pt(14), BODY)
# Right
tb(s, Inches(7.3), Inches(1.6), Inches(5.5), Inches(0.4), 'Three-Stage Analysis', Pt(22), BLUE, True)
bul(s, Inches(7.3), Inches(2.2), Inches(5.5), Inches(3.5), [
    '(1) Pearson correlations -- pairwise associations, alpha = 0.05',
    '(2) Hierarchical multiple regression -- 3 nested models, listwise deletion (n = 15)',
    '(3) Bootstrap mediation -- 5,000 resamples, percentile CIs (Preacher & Hayes, 2004)',
    'Software: Python 3.13 (pandas, scipy.stats, statsmodels)',
], Pt(15))
ftr(s, 7)

# ════════════════ SLIDE 8: RESULTS - CORRELATIONS ════════════════
s = blank(); bg(s); bar(s); sec(s, 'RESULTS'); tit(s, 'Descriptive Statistics & Key Correlations')
# Left
tb(s, Inches(1.0), Inches(1.6), Inches(5.5), Inches(0.4), 'Descriptive (N = 45)', Pt(20), BLUE, True)
ml(s, Inches(1.0), Inches(2.2), Inches(5.5), Inches(3.5), [
    ('Mean Distraction = 4.0 / 5 (SD = 1.00)', True, Pt(18)),
    ('  16-30 min distraction per class, on average', False, Pt(15)),
    ('40% report > 30 min distraction per class', False, Pt(16)),
    ('', False, Pt(6)),
    ('Mean seat distance = 2.18 (middle-to-back)', False, Pt(15)),
    ('Mean lateral position = 2.24 (side-center to edge)', False, Pt(15)),
    ('Mean course interest = 3.53 / 4', False, Pt(15)),
], Pt(14), BODY)
# Right
tb(s, Inches(7.3), Inches(1.6), Inches(5.5), Inches(0.4), 'Pearson Correlations', Pt(20), BLUE, True)
ml(s, Inches(7.3), Inches(2.2), Inches(5.5), Inches(3.5), [
    ('Seat Composite -> Distraction', True, Pt(16)),
    ('  r = +0.330, p = 0.027  *', False, Pt(16)),
    ('', False, Pt(4)),
    ('Lateral Position -> Distraction', True, Pt(16)),
    ('  r = +0.322, p = 0.040  *', False, Pt(16)),
    ('', False, Pt(4)),
    ('Distract Duration -> Distract Total', True, Pt(16)),
    ('  r = +0.663, p < 0.001  ***', False, Pt(16)),
    ('', False, Pt(4)),
    ('Seat Distance -> Influence(Distance)', True, Pt(16)),
    ('  r = -0.352, p = 0.026  *  (counterintuitive!)', False, Pt(16)),
], Pt(14), BODY)
ftr(s, 8)

# ════════════════ SLIDE 9: RESULTS - REGRESSION (native table) ════════════════
s = blank(); bg(s); bar(s); sec(s, 'RESULTS'); tit(s, 'Hierarchical Multiple Regression')

# Use native PowerPoint table for clean rendering
tbl_data = [
    ['Predictor',        'Model 1',  'Model 2',  'Model 3'],
    ['Seat Distance',    '0.852',    '0.866',    '0.578'],
    ['Lateral Position', '-0.151',   '-0.176',   '0.174'],
    ['Infl. (Distance)', '\u2014',    '-0.205',   '-0.389'],
    ['Infl. (Lateral)',  '\u2014',    '0.263',    '0.057'],
    ['Course Interest',  '\u2014',    '\u2014',    '0.617'],
    ['Peer Slacking',    '\u2014',    '\u2014',    '-0.063'],
]

fit_rows = [
    ['R-squared',  '0.301',  '0.331',  '0.601'],
    ['Adj. R-sq',  '0.185',  '0.063',  '-0.117'],
    ['F',          '2.58',  '1.23',  '0.84'],
    ['p (F)',      '0.117',  '0.357',  '0.616'],
    ['n',          '15',    '15',    '15'],
]

all_rows = tbl_data + [['', '', '', '']] + fit_rows  # separator row
n_rows = len(all_rows)
n_cols = 4

table_left = Inches(1.0)
table_top = Inches(1.55)
table_width = Inches(11.3)
row_height = Inches(0.305)
col_widths = [Inches(2.8), Inches(2.83), Inches(2.83), Inches(2.84)]

table_shape = s.shapes.add_table(n_rows, n_cols, table_left, table_top, table_width, row_height * n_rows)
table = table_shape.table

# Column widths
for j, w in enumerate(col_widths):
    table.columns[j].width = w

# Merge separator row
table.cell(7, 0).merge(table.cell(7, 3))

# Fill all cells
for i, row in enumerate(all_rows):
    for j, val in enumerate(row):
        cell = table.cell(i, j)
        cell.text = ''
        p = cell.text_frame.paragraphs[0]
        p.text = val
        p.font.name = 'Arial'
        p.font.size = Pt(13)
        if i == 0:
            # Header
            p.font.bold = True
            p.font.color.rgb = WHITE
            p.alignment = PP_ALIGN.CENTER
            cell.fill.solid()
            cell.fill.fore_color.rgb = BLUE
        elif i == 7:
            # Separator (merged)
            p.font.size = Pt(10)
            p.font.color.rgb = GRAY
            p.alignment = PP_ALIGN.CENTER
            cell.fill.solid()
            cell.fill.fore_color.rgb = BG
        elif i >= 8:
            # Fit rows
            p.font.size = Pt(12)
            p.font.color.rgb = BODY
            p.font.bold = True if i == 8 else False
            if j == 0:
                p.alignment = PP_ALIGN.LEFT
            else:
                p.alignment = PP_ALIGN.CENTER
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD if (i - 8) % 2 == 0 else WHITE
        else:
            # Data rows
            p.font.size = Pt(13)
            p.font.color.rgb = BODY
            if j == 0:
                p.alignment = PP_ALIGN.LEFT
            else:
                p.alignment = PP_ALIGN.CENTER
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD if i % 2 == 1 else WHITE

        # Vertical centering
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        # Padding
        cell.margin_left = Inches(0.1)
        cell.margin_right = Inches(0.1)
        cell.margin_top = Inches(0.02)
        cell.margin_bottom = Inches(0.02)

# Key message
note_y = table_top + (row_height * n_rows) + Inches(0.15)
tb(s, Inches(1.0), note_y, Inches(11.3), Inches(0.55),
   'Key issue: Only n = 15 complete cases. Cases-to-predictors ratio = 1.67:1 (minimum 10:1 recommended). Results are inconclusive.',
   Pt(14), BLUE)
ftr(s, 9)

# ════════════════ SLIDE 10: RESULTS - MEDIATION ════════════════
s = blank(); bg(s); bar(s); sec(s, 'RESULTS'); tit(s, 'Bootstrap Mediation (5,000 Resamples)')

models = [
    ('Model 1: Distance -> Influence(Dist) -> Distraction',
     'Indirect effect = 0.01\n95% CI [-0.16, 0.24]\nCI includes zero -> NOT significant'),
    ('Model 2: Lateral -> Influence(Lat) -> Distraction',
     'Indirect effect = 0.05\n95% CI [-0.04, 0.21]\nCI includes zero -> NOT significant'),
    ('Model 3: Composite -> Influence(Avg) -> Distraction',
     'Indirect effect = 0.02\n95% CI [-0.05, 0.15]\nCI includes zero -> NOT significant'),
]
for i, (path, result) in enumerate(models):
    x = Inches(0.7 + i * 4.2)
    card_shape = s.shapes.add_shape(1, x, Inches(2.2), Inches(4.0), Inches(4.5))
    card_shape.fill.solid(); card_shape.fill.fore_color.rgb = CARD; card_shape.line.fill.background()
    tb(s, x + Inches(0.3), Inches(2.4), Inches(3.4), Inches(0.9), path, Pt(15), NAVY, a=PP_ALIGN.CENTER)
    hline(s, x + Inches(0.5), Inches(3.4), Inches(3.0))
    tb(s, x + Inches(0.3), Inches(3.6), Inches(3.4), Inches(2.8), result, Pt(14), BODY, a=PP_ALIGN.CENTER)

tb(s, Inches(0.8), Inches(6.8), Inches(11.7), Inches(0.4),
   'Conclusion: No significant indirect effects. Perceived influence does NOT mediate the seat-distraction relationship (inconclusive due to low power).',
   Pt(13), BLUE)
ftr(s, 10)

# ════════════════ SLIDE 11: DISCUSSION ════════════════
s = blank(); bg(s); bar(s); sec(s, 'DISCUSSION & CONCLUSIONS'); tit(s, 'Key Findings, Limitations & Implications')
tb(s, Inches(1.0), Inches(1.6), Inches(5.5), Inches(0.4), 'Key Findings', Pt(20), BLUE, True)
bul(s, Inches(1.0), Inches(2.2), Inches(5.5), Inches(2.0), [
    'Significant correlations: worse seats -> more distraction (r = 0.33*)',
    'BUT: regression not significant (p = 0.117, underpowered)',
    'Mediation: no significant indirect effects',
], Pt(15))
tb(s, Inches(7.3), Inches(1.6), Inches(5.5), Inches(0.4), 'Limitations', Pt(20), BLUE, True)
bul(s, Inches(7.3), Inches(2.2), Inches(5.5), Inches(2.0), [
    'Small sample (N = 45, n = 15 for regression)',
    'Self-report only -- recall bias, common method bias',
    'Cross-sectional -- cannot establish causality',
    'Ordinal items treated as continuous',
], Pt(15))
tb(s, Inches(1.0), Inches(4.8), Inches(11.5), Inches(0.4), 'Implications & Future Directions', Pt(20), BLUE, True)
bul(s, Inches(1.0), Inches(5.4), Inches(11.5), Inches(1.2), [
    'Preliminary support for "front-and-center" seating to improve attention',
    'Future studies: larger samples (N > 200), objective measures (observation/eye-tracking), longitudinal/experimental designs',
    'This study serves as a methodological pilot -- demonstrates feasibility, underscores importance of adequate sample size',
], Pt(15))
ftr(s, 11)

# ════════════════ SLIDE 12: REFERENCES & DIVISION ════════════════
s = blank(); bg(s); bar(s); sec(s, 'REFERENCES & DIVISION OF WORK'); tit(s, 'References & Team Contributions')
# Left -- compact refs
tb(s, Inches(0.7), Inches(1.6), Inches(6.5), Inches(0.4), 'Key References', Pt(18), BLUE, True)
refs = [
    'Benedict & Hoag (2004). J. Econ. Educ., 35(3).',
    'Levine et al. (1980). Pers. Soc. Psychol. Bull., 6(3).',
    'Norman (2010). Adv. Health Sci. Educ., 15(5).',
    'Perkins & Wieman (2005). The Physics Teacher, 43(1).',
    'Podsakoff et al. (2003). J. Appl. Psychol., 88(5).',
    'Preacher & Hayes (2004). Behav. Res. Methods, 36(4).',
    'Shernoff et al. (2017). J. Environ. Psychol., 49.',
    'Stires (1980). Environ. & Behav., 12(2).',
    'Will et al. (2020). PLOS ONE, 15(8).',
]
ml(s, Inches(0.7), Inches(2.2), Inches(6.5), Inches(4.5),
   [(rf,) for rf in refs], Pt(12), BODY, Pt(16))

# Right -- division
tb(s, Inches(7.5), Inches(1.6), Inches(5.3), Inches(0.4), 'Division of Work', Pt(18), BLUE, True)
members = [
    ('Jiexuan Ren \u4efb\u6770\u8f69', 'Data cleaning, statistical programming, analysis scripts'),
    ('Hangxu Song \u5b8b\u822a\u65ed', 'Regression modeling, correlation analysis'),
    ('Quanyuanxi Chen \u9648\u5168\u8fdc\u516e', 'Literature review, verification, proofreading'),
    ('Tingyu Liu \u5218\u5ef7\u7389', 'Literature review, LaTeX compilation, presentation'),
]
for i, (name, role) in enumerate(members):
    y = Inches(2.2 + i * 1.15)
    tb(s, Inches(7.5), y, Inches(5.3), Inches(0.35), name, Pt(14), NAVY, True)
    tb(s, Inches(7.5), y + Inches(0.35), Inches(5.3), Inches(0.5), role, Pt(12), BODY)
tb(s, Inches(7.5), Inches(6.8), Inches(5.3), Inches(0.3),
   'All members: questionnaire distribution (~15 responses each)', Pt(10), GRAY)
ftr(s, 12)

# ── Save ──
out = r'E:\aiworkspace\大学英语作业\presentation.pptx'
prs.save(out)
print(f'Saved: {out} ({len(prs.slides)} slides)')
