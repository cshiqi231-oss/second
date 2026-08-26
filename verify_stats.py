# -*- coding: utf-8 -*-
"""Verify reported statistics against raw survey data."""
import sys; sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from scipy import stats
import statsmodels.api as sm

# Load data
df_raw = pd.read_csv(r"E:\aiworkspace\大学英语作业\实验原始数据.csv", encoding='utf-8-sig')
df_raw.columns = df_raw.columns.str.strip('"')

def encode_multi(x):
    return 1 if isinstance(x, str) and x.strip() != '' else 0

df = pd.DataFrame()
df['gender'] = df_raw.iloc[:,4].apply(lambda x: 1 if 'A.男' in str(x) else 0)
df['grade']  = df_raw.iloc[:,5].map({'A.大一':1,'B.大二':2,'C.大三':3,'D.大四':4,'E.研究生':5})

# Seat variables
seat_map = {'A.前排（总排数的约前1/3）':1,'B.中排（约中间1/3）':2,'C.后排（约后1/3）':3,'D.无特殊偏好':4}
df['seat_dist'] = df_raw.iloc[:,6].map(seat_map)
lat_map = {'A.教室中轴线区域（正中间列，正对黑板）':1,'B.教室侧中区域（中轴线左右1-2列）':2,'C.教室边缘区域（最左/最右列，靠近过道/墙壁）':3,'D.无特殊偏好':4}
df['lateral'] = df_raw.iloc[:,7].map(lat_map)
angle_map = {'A.平视（视线基本水平，无需明显抬头或低头）':1,'B.轻微仰视（需要稍微抬头，但幅度不大）':2,'C.明显仰视（需要明显抬头，颈部有感觉）':3,'D.轻微俯视（需要稍微低头）':4,'E.明显俯视（需要明显低头）':5}
df['view_angle'] = df_raw.iloc[:,8].map(angle_map)

# Distraction
dist_map = {'A.基本不走神（<1分钟）':1,'B.1-5分钟':2,'C.6-15分钟':3,'D.16-30分钟':4,'E.30分钟以上':5}
df['distract_total'] = df_raw.iloc[:,23].map(dist_map)
dur_map = {'A.0-1分钟':1,'B.1-3分钟':2,'C.3-5分钟':3,'D.5-10分钟':4,'E.10分钟以上':5}
df['distract_dur'] = df_raw.iloc[:,24].map(dur_map)

# Influence
infl_map = {'A.完全没有影响':1,'B.影响很小':2,'C.有一定影响':3,'D.影响很大':4}
df['influence_dist'] = df_raw.iloc[:,25].map(infl_map)
df['influence_lat']  = df_raw.iloc[:,26].map(infl_map)

# Participation
df['participation'] = df_raw.iloc[:,37].map({'A.0次':1,'B.1-2次':2})

# Teacher mobility
df['teacher_mob'] = df_raw.iloc[:,38].map({'A.A. 老师走下来会让我更专注':1,'B.B. 会让我专注程度略微上升':2,'C.C. 基本没影响':3,'D.D. 反而让我分心':4})

# Course/exam
df['course_interest'] = df_raw.iloc[:,41].map(infl_map)
df['exam_type'] = df_raw.iloc[:,42].map(infl_map)

# Peer slacking
df['peer_slack'] = df_raw.iloc[:,43].map({'A.绝大部分人在摸鱼':5,'B.少数人在摸鱼':4,'C.一两 个人在非关键时段摸鱼':3,'D.极少人偶尔碰一下':2,'E.没注意/不知道':1})

# Distraction factors count
df_factors = ['df_phone','df_peer','df_distance','df_hidden','df_edge','df_boring','df_tired']
for i, name in enumerate(df_factors):
    df[name] = df_raw.iloc[:,28+i].apply(encode_multi)
df['n_distfactors'] = df[[c for c in df_factors]].sum(axis=1)

# Clean versions (exclude "no preference" = 4)
df['seat_dist_clean'] = df['seat_dist'].replace(4, np.nan)
df['lateral_clean']   = df['lateral'].replace(4, np.nan)
df['seat_composite']  = df['seat_dist_clean'].fillna(2.5) + df['lateral_clean'].fillna(2.5)
df['influence_avg']   = df[['influence_dist','influence_lat']].mean(axis=1)

# ============================================================
# 1. DESCRIPTIVE STATISTICS (Table 1)
# ============================================================
print("="*70)
print("TABLE 1: DESCRIPTIVE STATISTICS — REPORTED vs ACTUAL")
print("="*70)

desc_vars = {
    'Seat Distance': ('seat_dist_clean', 1, 3),
    'Lateral Position': ('lateral_clean', 1, 3),
    'View Angle': ('view_angle', 1, 5),
    'Seat Composite': ('seat_composite', 2, 6),
    'Distraction Total': ('distract_total', 1, 5),
    'Distraction Duration': ('distract_dur', 2, 5),
    'Influence of Distance': ('influence_dist', 1, 4),
    'Influence of Lateral Pos.': ('influence_lat', 1, 4),
    'Participation': ('participation', 1, 2),
    'Teacher Mobility': ('teacher_mob', 1, 4),
    'Course Interest': ('course_interest', 1, 4),
    'Peer Slacking': ('peer_slack', 1, 4),
    'N. Distraction Factors': ('n_distfactors', 1, 7),
}

# Reported values from 12.docx / tex
reported_desc = {
    'Seat Distance': (2.17, 0.68, 1, 3),
    'Lateral Position': (2.17, 0.83, 1, 3),
    'View Angle': (2.58, 1.38, 1, 5),
    'Seat Composite': (4.41, 1.24, 2, 6),
    'Distraction Total': (4.00, 1.00, 1, 5),
    'Distraction Duration': (3.36, 1.13, 2, 5),
    'Influence of Distance': (2.78, 0.85, 1, 4),
    'Influence of Lateral Pos.': (2.42, 0.97, 1, 4),
    'Participation': (1.16, 0.37, 1, 2),
    'Teacher Mobility': (2.42, 1.12, 1, 4),
    'Course Interest': (3.53, 0.70, 1, 4),
    'Peer Slacking': (2.76, 1.52, 1, 4),
    'N. Distraction Factors': (3.71, 1.63, 1, 7),
}

issues = []
for name, (col, exp_min, exp_max) in desc_vars.items():
    s = df[col].dropna()
    actual = (round(s.mean(),2), round(s.std(),2), int(s.min()), int(s.max()))
    reported = reported_desc[name]
    ok = actual == reported
    print(f"  {name}: actual={actual}  reported={reported}  {'✓' if ok else '✗ MISMATCH'}")
    if not ok:
        issues.append(f"DESC: {name} — actual {actual} ≠ reported {reported}")

# ============================================================
# 2. CORRELATIONS (Table 2)
# ============================================================
print("\n" + "="*70)
print("TABLE 2: PEARSON CORRELATIONS — REPORTED vs ACTUAL")
print("="*70)

corr_pairs = [
    ("Seat Distance & Distraction Total", 'seat_dist_clean', 'distract_total', 0.215, 0.183),
    ("Lateral Position & Distraction Total", 'lateral_clean', 'distract_total', 0.322, 0.040),
    ("View Angle & Distraction Total", 'view_angle', 'distract_total', -0.224, 0.149),
    ("Seat Composite & Distraction Total", 'seat_composite', 'distract_total', 0.330, 0.027),
    ("Distraction Duration & Distraction Total", 'distract_dur', 'distract_total', 0.663, 0.001),
    ("Seat Distance & Influence (Distance)", 'seat_dist_clean', 'influence_dist', -0.352, 0.026),
    ("Lateral Position & Influence (Lateral)", 'lateral_clean', 'influence_lat', -0.182, 0.256),
    ("Seat Composite & Influence (Avg)", 'seat_composite', 'influence_avg', -0.328, 0.028),
    ("Influence (Distance) & Distraction Total", 'influence_dist', 'distract_total', -0.080, 0.600),
    ("Influence (Lateral) & Distraction Total", 'influence_lat', 'distract_total', -0.212, 0.162),
    ("Course Interest & Distraction Total", 'course_interest', 'distract_total', 0.034, 0.829),
    ("Participation & Distraction Total", 'participation', 'distract_total', -0.255, 0.099),
]

for name, c1, c2, exp_r, exp_p in corr_pairs:
    mask = df[c1].notna() & df[c2].notna()
    n = mask.sum()
    r, p = stats.pearsonr(df.loc[mask, c1], df.loc[mask, c2])
    r_match = abs(r - exp_r) < 0.005
    p_match = abs(p - exp_p) < 0.005
    ok = r_match and p_match
    print(f"  {name}: r={r:.3f} (rep:{exp_r}) p={p:.4f} (rep:{exp_p}) n={n} {'✓' if ok else '✗'}")
    if not ok:
        issues.append(f"CORR: {name} — r={r:.4f} p={p:.4f} vs reported r={exp_r} p={exp_p}")

# ============================================================
# 3. REGRESSION (Table 3) — Model 1
# ============================================================
print("\n" + "="*70)
print("TABLE 3: REGRESSION — REPORTED vs ACTUAL")
print("="*70)

# Use only complete cases for regression
reg_vars = ['distract_total','seat_dist_clean','lateral_clean','influence_dist','influence_lat',
            'course_interest','peer_slack','participation','n_distfactors','teacher_mob']
reg_df = df[reg_vars].dropna()
print(f"  Regression N = {len(reg_df)} (reported N=15)")

# Model 1
X1 = sm.add_constant(reg_df[['seat_dist_clean','lateral_clean']])
m1 = sm.OLS(reg_df['distract_total'], X1).fit()

print(f"\n  Model 1:")
print(f"    R²={m1.rsquared:.4f} (rep:0.301), Adj R²={m1.rsquared_adj:.4f} (rep:0.185)")
print(f"    F={m1.fvalue:.2f} (rep:2.58), p(F)={m1.f_pvalue:.4f} (rep:0.117)")
for var, r_b, r_se in [('seat_dist_clean',0.852,0.502),('lateral_clean',-0.151,0.433)]:
    a_b = m1.params[var]; a_se = m1.bse[var]
    ok = abs(a_b-r_b)<0.005 and abs(a_se-r_se)<0.005
    print(f"    {var}: b={a_b:.3f} (rep:{r_b}) SE={a_se:.3f} (rep:{r_se}) {'✓' if ok else '✗'}")

# Model 2
X2 = sm.add_constant(reg_df[['seat_dist_clean','lateral_clean','influence_dist','influence_lat']])
m2 = sm.OLS(reg_df['distract_total'], X2).fit()

print(f"\n  Model 2:")
print(f"    R²={m2.rsquared:.4f} (rep:0.331), Adj R²={m2.rsquared_adj:.4f} (rep:0.063)")
print(f"    F={m2.fvalue:.2f} (rep:1.23), p(F)={m2.f_pvalue:.4f} (rep:0.357)")

# Model 3
X3 = sm.add_constant(reg_df[['seat_dist_clean','lateral_clean','influence_dist','influence_lat',
                              'course_interest','peer_slack','participation','n_distfactors','teacher_mob']])
m3 = sm.OLS(reg_df['distract_total'], X3).fit()

print(f"\n  Model 3:")
print(f"    R²={m3.rsquared:.4f} (rep:0.601), Adj R²={m3.rsquared_adj:.4f} (rep:-0.117)")
print(f"    F={m3.fvalue:.2f} (rep:0.84), p(F)={m3.f_pvalue:.4f} (rep:0.616)")
for var, r_b, r_se in [('course_interest',0.617,0.617),('peer_slack',-0.063,0.423),
                         ('participation',-1.591,1.484),('n_distfactors',-0.122,0.337),
                         ('teacher_mob',-0.863,0.702)]:
    if var in m3.params:
        a_b = m3.params[var]; a_se = m3.bse[var]
        ok = abs(a_b-r_b)<0.005 and abs(a_se-r_se)<0.005
        print(f"    {var}: b={a_b:.3f} (rep:{r_b}) SE={a_se:.3f} (rep:{r_se}) {'✓' if ok else '✗'}")

# ============================================================
# 4. SUMMARY
# ============================================================
print("\n" + "="*70)
print("SUMMARY OF DISCREPANCIES")
print("="*70)
if issues:
    for i in issues:
        print(f"  ⚠ {i}")
else:
    print("  ✓ All values match within rounding tolerance (0.005)")

print(f"\nTotal checks: {len(desc_vars)+len(corr_pairs)+10} | Issues: {len(issues)}")
