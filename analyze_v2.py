#!/usr/bin/env python3
"""
Classroom Seating & Attention Survey — Statistical Analysis (v2)
Performs: Pearson correlation, hierarchical multiple regression, mediation analysis.
"""
import pandas as pd, numpy as np
from scipy import stats
import statsmodels.api as sm
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# 1. DATA LOADING & CLEANING
# ============================================================
print("=" * 60)
print("1. DATA LOADING & ENCODING")
print("=" * 60)

df_raw = pd.read_csv(r"E:\aiworkspace\大学英语作业\26667518_202605191831031902.csv", encoding='utf-8-sig')
df_raw.columns = df_raw.columns.str.strip('"')
print(f"Raw data: {df_raw.shape[0]} respondents, {df_raw.shape[1]} columns")

# --- Encoding helpers ---
def encode_select(x, prefix):
    """Binary encode: 1 if option starts with prefix, 0 otherwise."""
    s = str(x).strip()
    return 1 if s.startswith(prefix) else 0

def encode_multi(x):
    """Binary encode: 1 if non-empty string, 0 otherwise."""
    return 1 if isinstance(x, str) and x.strip() != '' else 0

df = pd.DataFrame()
df['id'] = range(1, len(df_raw) + 1)

# Demographics
df['gender']      = df_raw.iloc[:,4].apply(lambda x: 1 if 'A.男' in str(x) else 0)
df['grade']       = df_raw.iloc[:,5].map({'A.大一':1,'B.大二':2,'C.大三':3,'D.大四':4,'E.研究生':5})
df['seat_dist']   = df_raw.iloc[:,6].map({'A.前排（总排数的约前1/3）':1,'B.中排（约中间1/3）':2,'C.后排（约后1/3）':3,'D.无特殊偏好':4})
df['lateral']     = df_raw.iloc[:,7].map({'A.教室中轴线区域（正中间列，正对黑板）':1,'B.教室侧中区域（中轴线左右1-2列）':2,'C.教室边缘区域（最左/最右列，靠近过道/墙壁）':3,'D.无特殊偏好':4})
df['view_angle']  = df_raw.iloc[:,8].map({'A.平视（视线基本水平，无需明显抬头或低头）':1,'B.轻微仰视（需要稍微抬头，但幅度不大）':2,'C.明显仰视（需要明显抬头，颈部有感觉）':3,'D.轻微俯视（需要稍微低头）':4,'E.明显俯视（需要明显低头）':5})

# Special positions (binary)
df['special_first'] = df_raw.iloc[:,9].apply(encode_multi)
df['special_last']  = df_raw.iloc[:,10].apply(encode_multi)
df['special_window']= df_raw.iloc[:,11].apply(encode_multi)
df['special_aisle'] = df_raw.iloc[:,12].apply(encode_multi)
df['special_none']  = df_raw.iloc[:,13].apply(encode_multi)

# Dependent variables
dist_total_map = {'A.基本不走神（<1分钟）':1,'B.1-5分钟':2,'C.6-15分钟':3,'D.16-30分钟':4,'E.30分钟以上':5}
df['distract_total'] = df_raw.iloc[:,23].map(dist_total_map)
dist_dur_map = {'A.0-1分钟':1,'B.1-3分钟':2,'C.3-5分钟':3,'D.5-10分钟':4,'E.10分钟以上':5}
df['distract_dur'] = df_raw.iloc[:,24].map(dist_dur_map)

# Influence perception (1=no influence ... 4=large influence)
infl_map = {'A.完全没有影响':1,'B.影响很小':2,'C.有一定影响':3,'D.影响很大':4}
df['influence_dist'] = df_raw.iloc[:,25].map(infl_map)
df['influence_lat']  = df_raw.iloc[:,26].map(infl_map)

# Participation
df['participation'] = df_raw.iloc[:,37].map({'A.0次':1,'B.1-2次':2})

# Teacher mobility
df['teacher_mob'] = df_raw.iloc[:,38].map({'A.A. 老师走下来会让我更专注':1,'B.B. 会让我专注程度略微上升':2,'C.C. 基本没影响':3,'D.D. 反而让我分心':4})

# Hypothetical scenarios
hypo_map = {'A.明显减少':1,'B.略有减少':2,'C.基本不变':3,'D.略有增加':4}
df['hypo_near'] = df_raw.iloc[:,39].map(hypo_map)
df['hypo_far']  = df_raw.iloc[:,40].map(hypo_map)

# Course/exam influence
df['course_interest'] = df_raw.iloc[:,41].map(infl_map)
df['exam_type']       = df_raw.iloc[:,42].map(infl_map)

# Peer slacking
df['peer_slack'] = df_raw.iloc[:,43].map({'A.绝大部分人在摸鱼':5,'B.少数人在摸鱼':4,'C.一两 个人在非关键时段摸鱼':3,'D.极少人偶尔碰一下':2,'E.没注意/不知道':1})

# Distraction factors (binary)
df['df_phone']   = df_raw.iloc[:,28].apply(encode_multi)
df['df_peer']    = df_raw.iloc[:,29].apply(encode_multi)
df['df_distance'] = df_raw.iloc[:,30].apply(encode_multi)
df['df_hidden']  = df_raw.iloc[:,31].apply(encode_multi)
df['df_edge']    = df_raw.iloc[:,32].apply(encode_multi)
df['df_boring']  = df_raw.iloc[:,33].apply(encode_multi)
df['df_tired']   = df_raw.iloc[:,34].apply(encode_multi)

# Seat reasons (binary)
df['reason_see']   = df_raw.iloc[:,14].apply(encode_multi)
df['reason_hear']  = df_raw.iloc[:,15].apply(encode_multi)
df['reason_hide']  = df_raw.iloc[:,16].apply(encode_multi)
df['reason_chat']  = df_raw.iloc[:,17].apply(encode_multi)
df['reason_exit']  = df_raw.iloc[:,18].apply(encode_multi)
df['reason_light'] = df_raw.iloc[:,19].apply(encode_multi)
df['reason_friend']= df_raw.iloc[:,20].apply(encode_multi)

# Clean seat variables (exclude "no preference")
df['seat_dist_clean'] = df['seat_dist'].replace(4, np.nan)
df['lateral_clean']   = df['lateral'].replace(4, np.nan)

# Seat composite (continuous-ish)
df['seat_composite'] = df['seat_dist_clean'].fillna(2.5) + df['lateral_clean'].fillna(2.5)

# Average perceived influence
df['influence_avg'] = df[['influence_dist','influence_lat']].mean(axis=1)

# Number of distraction factors checked
df['n_distfactors'] = df[['df_phone','df_peer','df_distance','df_hidden','df_edge','df_boring','df_tired']].sum(axis=1)

print(f"\nDistract total distribution: M={df['distract_total'].mean():.2f}, SD={df['distract_total'].std():.2f}")
print(f"  {df['distract_total'].value_counts().sort_index().to_dict()}")

# ============================================================
# 2. PEARSON CORRELATION ANALYSIS
# ============================================================
print("\n" + "=" * 60)
print("2. PEARSON CORRELATION ANALYSIS")
print("=" * 60)

corr_specs = [
    # (Label X, Label Y, col_x, col_y)
    ("Seat Distance", "Distraction Total", "seat_dist_clean", "distract_total"),
    ("Lateral Position", "Distraction Total", "lateral_clean", "distract_total"),
    ("View Angle", "Distraction Total", "view_angle", "distract_total"),
    ("Seat Composite", "Distraction Total", "seat_composite", "distract_total"),
    ("Distraction Duration", "Distraction Total", "distract_dur", "distract_total"),
    ("Seat Distance", "Influence (Distance)", "seat_dist_clean", "influence_dist"),
    ("Lateral Position", "Influence (Lateral)", "lateral_clean", "influence_lat"),
    ("Seat Composite", "Influence (Avg)", "seat_composite", "influence_avg"),
    ("Influence (Distance)", "Distraction Total", "influence_dist", "distract_total"),
    ("Influence (Lateral)", "Distraction Total", "influence_lat", "distract_total"),
    ("Influence (Avg)", "Distraction Total", "influence_avg", "distract_total"),
    ("Course Interest", "Distraction Total", "course_interest", "distract_total"),
    ("Exam Type", "Distraction Total", "exam_type", "distract_total"),
    ("Peer Slacking", "Distraction Total", "peer_slack", "distract_total"),
    ("Teacher Mobility", "Distraction Total", "teacher_mob", "distract_total"),
    ("Participation", "Distraction Total", "participation", "distract_total"),
    ("N Distract Factors", "Distraction Total", "n_distfactors", "distract_total"),
    ("Seat Distance", "Hypo Near-Center", "seat_dist_clean", "hypo_near"),
    ("\\# Distfactors", "Seat Composite", "n_distfactors", "seat_composite"),
    ("Gender", "Distraction Total", "gender", "distract_total"),
]

print(f"\n{'Variable Pair':<45s} {'r':>7s} {'p':>7s} {'N':>4s}  Sig")
print("-" * 80)

corr_results = []
for lab_x, lab_y, cx, cy in corr_specs:
    valid = df[[cx,cy]].dropna()
    n = len(valid)
    try:
        pr = stats.pearsonr(valid[cx].values, valid[cy].values)
        r, p = float(pr.statistic), float(pr.pvalue)
    except:
        r, p = np.nan, 1.0
    sig = '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''
    print(f"{lab_x} vs {lab_y:<40s} {r:+7.3f} {p:7.4f} {n:4d}  {sig}")
    corr_results.append({
        'label_x': lab_x, 'label_y': lab_y, 'r': r, 'p': p, 'n': n, 'sig': sig
    })

# ============================================================
# 3. HIERARCHICAL MULTIPLE REGRESSION (Redesigned)
# ============================================================
print("\n" + "=" * 60)
print("3. HIERARCHICAL MULTIPLE REGRESSION")
print("=" * 60)

# Use clean seat vars (exclude "no preference") + key ordinal covariates
# Model 1: seat_dist_clean + lateral_clean (N≈33 after dropping no-preference)
# Model 2: + influence_dist + influence_lat (perceived influence mediators)
# Model 3: + course_interest + peer_slack + participation + n_distfactors

model_vars = ['distract_total', 'seat_dist_clean', 'lateral_clean',
              'influence_dist', 'influence_lat', 'course_interest',
              'peer_slack', 'participation', 'n_distfactors',
              'teacher_mob', 'view_angle']

reg_df = df[model_vars].dropna()
print(f"Complete cases (all ordinal vars): {len(reg_df)} / {len(df)}")

# Model 1: Seat position only
X1_cols = ['seat_dist_clean', 'lateral_clean']
X1 = sm.add_constant(reg_df[X1_cols])
y = reg_df['distract_total']
reg1 = sm.OLS(y, X1).fit()

# Model 2: + perceived influence (mediation path)
X2_cols = X1_cols + ['influence_dist', 'influence_lat']
X2 = sm.add_constant(reg_df[X2_cols])
reg2 = sm.OLS(y, X2).fit()

# Model 3: + covariates
X3_cols = X2_cols + ['course_interest', 'peer_slack', 'participation', 'n_distfactors', 'teacher_mob']
X3 = sm.add_constant(reg_df[X3_cols])
reg3 = sm.OLS(y, X3).fit()

models = {'Model 1': reg1, 'Model 2': reg2, 'Model 3': reg3}

var_labels = {
    'const': '(Intercept)',
    'seat_dist_clean': 'Seat Distance',
    'lateral_clean': 'Lateral Position',
    'influence_dist': 'Influence (Distance)',
    'influence_lat': 'Influence (Lateral)',
    'course_interest': 'Course Interest',
    'peer_slack': 'Peer Slacking',
    'participation': 'Participation',
    'n_distfactors': 'N. Distraction Factors',
    'teacher_mob': 'Teacher Mobility',
    'view_angle': 'View Angle',
}

for name, model in models.items():
    print(f"\n--- {name} ---")
    print(f"R² = {model.rsquared:.4f}, Adj R² = {model.rsquared_adj:.4f}")
    print(f"F({int(model.df_model)},{int(model.df_resid)}) = {model.fvalue:.4f}, p = {model.f_pvalue:.4f}")
    print(f"{'Predictor':<25s} {'b':>8s} {'SE':>8s} {'t':>8s} {'p':>8s}")
    print("-" * 65)
    for v in model.params.index:
        label = var_labels.get(v, v)
        b = model.params[v]
        se = model.bse[v]
        t = model.tvalues[v]
        p = model.pvalues[v]
        sig = '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''
        print(f"{label:<25s} {b:8.4f} {se:8.4f} {t:+7.3f} {p:8.4f} {sig}")

# ============================================================
# 4. MEDIATION EFFECT ANALYSIS (Bootstrap)
# ============================================================
print("\n" + "=" * 60)
print("4. MEDIATION ANALYSIS (Bootstrap 5000 resamples)")
print("=" * 60)

def bootstrap_mediation(df, X_col, M_col, Y_col, n_boot=5000, seed=42):
    """Bootstrap mediation: X → M → Y. Returns dict of estimates."""
    np.random.seed(seed)
    n = len(df)
    
    # Point estimates
    Xm = sm.add_constant(df[[X_col]])
    a_m = sm.OLS(df[M_col], Xm).fit()
    a = float(a_m.params.iloc[1])
    a_p = float(a_m.pvalues.iloc[1])
    
    XM = sm.add_constant(df[[X_col, M_col]])
    bm = sm.OLS(df[Y_col], XM).fit()
    b = float(bm.params.iloc[2])
    b_p = float(bm.pvalues.iloc[2])
    c_prime = float(bm.params.iloc[1])
    
    c_m = sm.OLS(df[Y_col], Xm).fit()
    c = float(c_m.params.iloc[1])
    c_p = float(c_m.pvalues.iloc[1])
    
    ab = a * b
    
    # Bootstrap
    boot_ab = np.zeros(n_boot)
    for i in range(n_boot):
        idx = np.random.choice(n, size=n, replace=True)
        bdf = df.iloc[idx]
        try:
            ba = float(sm.OLS(bdf[M_col], sm.add_constant(bdf[[X_col]])).fit().params.iloc[1])
            bb = float(sm.OLS(bdf[Y_col], sm.add_constant(bdf[[X_col, M_col]])).fit().params.iloc[2])
            boot_ab[i] = ba * bb
        except:
            boot_ab[i] = np.nan
    
    valid = boot_ab[~np.isnan(boot_ab)]
    ab_ci = (np.percentile(valid, 2.5), np.percentile(valid, 97.5))
    ab_se = np.std(valid, ddof=1)
    
    return {
        'a': a, 'a_p': a_p, 'b': b, 'b_p': b_p,
        'c': c, 'c_p': c_p, 'cp': c_prime,
        'ab': ab, 'ab_ci': ab_ci, 'ab_se': ab_se,
        'n_valid': len(valid)
    }

# Mediation 1: Seat Distance → Influence Distance → Distract Total
print("\n--- Mediation Model 1 ---")
print("Path: Seat Distance (X) → Perceived Influence of Distance (M) → Distraction Total (Y)")
md1 = df[['seat_dist_clean','influence_dist','distract_total']].dropna()
print(f"N = {len(md1)}")
med1 = bootstrap_mediation(md1, 'seat_dist_clean','influence_dist','distract_total')
print(f"  Path a (X→M):  {med1['a']:+.4f} (p={med1['a_p']:.4f})")
print(f"  Path b (M→Y):  {med1['b']:+.4f} (p={med1['b_p']:.4f})")
print(f"  Total c:        {med1['c']:+.4f} (p={med1['c_p']:.4f})")
print(f"  Direct c':      {med1['cp']:+.4f}")
print(f"  Indirect ab:    {med1['ab']:+.4f}  95% CI [{med1['ab_ci'][0]:+.4f}, {med1['ab_ci'][1]:+.4f}]")
sig = "SIGNIFICANT" if med1['ab_ci'][0]*med1['ab_ci'][1] > 0 else "NOT significant"
print(f"  → Indirect effect is {sig}")
print(f"  Mediation proportion: {abs(med1['ab'])/max(abs(med1['c']),1e-10):.1%}")

# Mediation 2: Lateral → Influence Lateral → Distract Total
print("\n--- Mediation Model 2 ---")
print("Path: Lateral Position (X) → Perceived Influence of Lateral (M) → Distraction Total (Y)")
md2 = df[['lateral_clean','influence_lat','distract_total']].dropna()
print(f"N = {len(md2)}")
med2 = bootstrap_mediation(md2, 'lateral_clean','influence_lat','distract_total')
print(f"  Path a (X→M):  {med2['a']:+.4f} (p={med2['a_p']:.4f})")
print(f"  Path b (M→Y):  {med2['b']:+.4f} (p={med2['b_p']:.4f})")
print(f"  Total c:        {med2['c']:+.4f} (p={med2['c_p']:.4f})")
print(f"  Direct c':      {med2['cp']:+.4f}")
print(f"  Indirect ab:    {med2['ab']:+.4f}  95% CI [{med2['ab_ci'][0]:+.4f}, {med2['ab_ci'][1]:+.4f}]")
sig = "SIGNIFICANT" if med2['ab_ci'][0]*med2['ab_ci'][1] > 0 else "NOT significant"
print(f"  → Indirect effect is {sig}")
print(f"  Mediation proportion: {abs(med2['ab'])/max(abs(med2['c']),1e-10):.1%}")

# Mediation 3: Seat Composite → Average Influence → Distract Total
print("\n--- Mediation Model 3 ---")
print("Path: Seat Composite (X) → Average Perceived Influence (M) → Distraction Total (Y)")
md3 = df[['seat_composite','influence_avg','distract_total']].dropna()
print(f"N = {len(md3)}")
med3 = bootstrap_mediation(md3, 'seat_composite','influence_avg','distract_total')
print(f"  Path a (X→M):  {med3['a']:+.4f} (p={med3['a_p']:.4f})")
print(f"  Path b (M→Y):  {med3['b']:+.4f} (p={med3['b_p']:.4f})")
print(f"  Total c:        {med3['c']:+.4f} (p={med3['c_p']:.4f})")
print(f"  Direct c':      {med3['cp']:+.4f}")
print(f"  Indirect ab:    {med3['ab']:+.4f}  95% CI [{med3['ab_ci'][0]:+.4f}, {med3['ab_ci'][1]:+.4f}]")
sig = "SIGNIFICANT" if med3['ab_ci'][0]*med3['ab_ci'][1] > 0 else "NOT significant"
print(f"  → Indirect effect is {sig}")
print(f"  Mediation proportion: {abs(med3['ab'])/max(abs(med3['c']),1e-10):.1%}")

# ============================================================
# 5. GENERATE LaTeX TABLES
# ============================================================
print("\n" + "=" * 60)
print("5. GENERATING LaTeX TABLES")
print("=" * 60)

def fmt_coef(b, se, p):
    s = '^{***}' if p < 0.001 else '^{**}' if p < 0.01 else '^{*}' if p < 0.05 else ''
    return f"${b:.3f}{s}$ ({se:.3f})"

def fmt_r(r, p):
    s = '^{***}' if p < 0.001 else '^{**}' if p < 0.01 else '^{*}' if p < 0.05 else ''
    return f"${r:+.3f}{s}$"

# --- Correlation Table ---
tex_corr = r"""\begin{table}[htbp]
\centering
\caption{Pearson Correlation Coefficients Between Classroom Seating Variables and Attention Distraction}
\label{tab:pearson}
\begin{tabular}{lrrrl}
\hline
\textbf{Variable Pair} & $r$ & $p$ & $N$ & \textbf{Sig.} \\
\hline
"""
for cr in corr_results:
    tex_corr += f"{cr['label_x']} \\& {cr['label_y']} & {fmt_r(cr['r'], cr['p'])} & {cr['p']:.4f} & {cr['n']} & {cr['sig'] or 'ns'} \\\\\n"

tex_corr += r"""\hline
\end{tabular}
\begin{tablenotes}
\flushleft\small
\textit{Note.} ~$^{***}p<.001$, $^{**}p<.01$, $^{*}p<.05$, ns = not significant. Pairwise complete observations used. $N=45$ total respondents; sample sizes vary due to ``no preference'' responses excluded from seat distance/lateral analyses.
\end{tablenotes}
\end{table}
"""

with open(r"E:\aiworkspace\大学英语作业\table_corr.tex", 'w', encoding='utf-8') as f:
    f.write(tex_corr)
print("Written: table_corr.tex")

# --- Regression Table ---
tex_reg = r"""\begin{table}[htbp]
\centering
\caption{Hierarchical Multiple Regression Predicting Classroom Attention Distraction}
\label{tab:regression}
\begin{tabular}{lccc}
\hline
\textbf{Predictor} & \textbf{Model 1} & \textbf{Model 2} & \textbf{Model 3} \\
& $b$ (SE) & $b$ (SE) & $b$ (SE) \\
\hline
"""

all_preds = ['seat_dist_clean','lateral_clean','influence_dist','influence_lat',
             'course_interest','peer_slack','participation','n_distfactors','teacher_mob']

for var in all_preds:
    label = var_labels[var]
    row = f"{label} "
    for model in [reg1, reg2, reg3]:
        if var in model.params.index:
            row += f"& {fmt_coef(model.params[var], model.bse[var], model.pvalues[var])} "
        else:
            row += "& --- "
    row += r"\\" + "\n"
    tex_reg += row

tex_reg += r"\hline" + "\n"
tex_reg += f"$R^2$ & {reg1.rsquared:.3f} & {reg2.rsquared:.3f} & {reg3.rsquared:.3f} \\\\\n"
tex_reg += f"Adj. $R^2$ & {reg1.rsquared_adj:.3f} & {reg2.rsquared_adj:.3f} & {reg3.rsquared_adj:.3f} \\\\\n"
tex_reg += f"$F$ & {reg1.fvalue:.2f} & {reg2.fvalue:.2f} & {reg3.fvalue:.2f} \\\\\n"
tex_reg += f"$p$ (F) & {reg1.f_pvalue:.4f} & {reg2.f_pvalue:.4f} & {reg3.f_pvalue:.4f} \\\\\n"
tex_reg += f"$N$ & {int(reg1.nobs)} & {int(reg2.nobs)} & {int(reg3.nobs)} \\\\\n"
tex_reg += r"""\hline
\end{tabular}
\begin{tablenotes}
\flushleft\small
\textit{Note.} ~$^{***}p<.001$, $^{**}p<.01$, $^{*}p<.05$. Model 1: seat position only. Model 2: adds perceived influence. Model 3: adds individual covariates. Dependent variable: average total distraction time per class period (1--5 ordinal). Respondents with ``no preference'' for seat position excluded (listwise deletion).
\end{tablenotes}
\end{table}
"""

with open(r"E:\aiworkspace\大学英语作业\table_reg.tex", 'w', encoding='utf-8') as f:
    f.write(tex_reg)
print("Written: table_reg.tex")

# --- Mediation Table ---
def fmt_ci(ci):
    return f"[{ci[0]:.4f}, {ci[1]:.4f}]"

tex_med = r"""\begin{table}[htbp]
\centering
\caption{Bootstrap Mediation Analysis (5,000 Resamples)}
\label{tab:mediation}
\begin{tabular}{lccc}
\hline
\textbf{Parameter} & \textbf{Model 1} & \textbf{Model 2} & \textbf{Model 3} \\
 & Dist$\rightarrow$Infl$\rightarrow$Distr & Lat$\rightarrow$Infl-L$\rightarrow$Distr & Comp$\rightarrow$Infl-Avg$\rightarrow$Distr \\
\hline
"""
tex_med += f"Total effect ($c$) & {med1['c']:.4f} & {med2['c']:.4f} & {med3['c']:.4f} \\\\\n"
tex_med += f"Direct effect ($c'$) & {med1['cp']:.4f} & {med2['cp']:.4f} & {med3['cp']:.4f} \\\\\n"
tex_med += r"\hline" + "\n"
tex_med += f"Path $a$ ($X \\rightarrow M$) & {med1['a']:.4f} & {med2['a']:.4f} & {med3['a']:.4f} \\\\\n"
tex_med += f"Path $b$ ($M \\rightarrow Y$) & {med1['b']:.4f} & {med2['b']:.4f} & {med3['b']:.4f} \\\\\n"
tex_med += r"\hline" + "\n"
tex_med += f"\\textbf{{Indirect ($ab$)}} & \\textbf{{{med1['ab']:.4f}}} & \\textbf{{{med2['ab']:.4f}}} & \\textbf{{{med3['ab']:.4f}}} \\\\\n"
tex_med += f"95\\% Bootstrap CI & {fmt_ci(med1['ab_ci'])} & {fmt_ci(med2['ab_ci'])} & {fmt_ci(med3['ab_ci'])} \\\\\n"
pct1 = f"{abs(med1['ab'])/max(abs(med1['c']),1e-10):.1%}".replace('%', '\\%')
pct2 = f"{abs(med2['ab'])/max(abs(med2['c']),1e-10):.1%}".replace('%', '\\%')
pct3 = f"{abs(med3['ab'])/max(abs(med3['c']),1e-10):.1%}".replace('%', '\\%')
tex_med += f"Mediation \\% & {pct1} & {pct2} & {pct3} \\\\\n"
sig1 = "Yes" if med1['ab_ci'][0]*med1['ab_ci'][1] > 0 else "No"
sig2 = "Yes" if med2['ab_ci'][0]*med2['ab_ci'][1] > 0 else "No"
sig3 = "Yes" if med3['ab_ci'][0]*med3['ab_ci'][1] > 0 else "No"
tex_med += f"Significant? & {sig1} & {sig2} & {sig3} \\\\\n"
tex_med += r"""\hline
\end{tabular}
\begin{tablenotes}
\flushleft\small
\textit{Note.} Model 1: Seat Distance $\rightarrow$ Perceived Influence of Distance $\rightarrow$ Distraction Total. Model 2: Lateral Position $\rightarrow$ Perceived Influence of Lateral Position $\rightarrow$ Distraction Total. Model 3: Seat Composite $\rightarrow$ Average Perceived Influence $\rightarrow$ Distraction Total. Bootstrap percentile CIs based on 5,000 resamples. Significance determined by whether the 95\% CI for the indirect effect includes zero.
\end{tablenotes}
\end{table}
"""

with open(r"E:\aiworkspace\大学英语作业\table_med.tex", 'w', encoding='utf-8') as f:
    f.write(tex_med)
print("Written: table_med.tex")

# --- Descriptive Statistics Table ---
tex_desc = r"""\begin{table}[htbp]
\centering
\caption{Descriptive Statistics of Key Variables}
\label{tab:descriptive}
\begin{tabular}{lcccc}
\hline
\textbf{Variable} & $M$ & $SD$ & \textbf{Min} & \textbf{Max} \\
\hline
"""
desc_vars = [
    ('Seat Distance (1=Front, 3=Back)', 'seat_dist_clean'),
    ('Lateral Position (1=Center, 3=Edge)', 'lateral_clean'),
    ('View Angle (1=Level, 5=Look-down)', 'view_angle'),
    ('Seat Composite (2=Best, 6=Worst)', 'seat_composite'),
    ('Distraction Total (1=Never, 5=30min+)', 'distract_total'),
    ('Distraction Duration (1=0-1min, 5=10min+)', 'distract_dur'),
    ('Influence of Distance (1=None, 4=Large)', 'influence_dist'),
    ('Influence of Lateral Pos. (1=None, 4=Large)', 'influence_lat'),
    ('Participation (1=0 times, 2=1-2 times)', 'participation'),
    ('Teacher Mobility (1=More focused, 4=Distracted)', 'teacher_mob'),
    ('Course Interest (1=None, 4=Large)', 'course_interest'),
    ('Peer Slacking (1=Unaware, 5=Most slack)', 'peer_slack'),
    ('N. Distraction Factors (0-7)', 'n_distfactors'),
]

for label, col in desc_vars:
    vals = df[col].dropna()
    tex_desc += f"{label} & {vals.mean():.2f} & {vals.std():.2f} & {vals.min():.0f} & {vals.max():.0f} \\\\\n"

tex_desc += r"""\hline
\end{tabular}
\begin{tablenotes}
\flushleft\small
\textit{Note.} $N=45$ for most variables. Seat distance and lateral position exclude respondents who selected ``no preference'' ($n=33$).
\end{tablenotes}
\end{table}
"""

with open(r"E:\aiworkspace\大学英语作业\table_desc.tex", 'w', encoding='utf-8') as f:
    f.write(tex_desc)
print("Written: table_desc.tex")

# ============================================================
# 6. SAVE KEY RESULTS FOR LaTeX REPORT
# ============================================================
print("\n" + "=" * 60)
print("6. KEY RESULTS SUMMARY")
print("=" * 60)

# Find significant predictors in Model 3
print("\nSignificant predictors in final Model 3:")
for v in reg3.params.index:
    if v != 'const' and reg3.pvalues[v] < 0.05:
        print(f"  {var_labels[v]}: b={reg3.params[v]:.4f}, p={reg3.pvalues[v]:.4f}")

# Summary
print("\n--- SUMMARY FOR REPORT ---")
print(f"N total: {len(df)}")
print(f"Male/Female: {df['gender'].sum()}/{len(df)-df['gender'].sum()}")
print(f"Mean distraction: {df['distract_total'].mean():.2f} (SD={df['distract_total'].std():.2f})")
print(f"Most common distraction level: {df['distract_total'].value_counts().idxmax()} (n={df['distract_total'].value_counts().max()})")

# Find strongest correlation with distract_total
best = max([cr for cr in corr_results if cr['label_y'] == 'Distraction Total' and cr['label_x'] != 'Distraction Duration'], 
           key=lambda x: abs(x['r']) if not np.isnan(x['r']) else 0)
print(f"Strongest seat-related correlation: {best['label_x']} r={best['r']:+.3f} p={best['p']:.4f}")

print("\nDone. All LaTeX tables generated.")
