#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate paper outline .docx for the College English IV research project."""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

for s in doc.sections:
    s.top_margin = Inches(1.0)
    s.bottom_margin = Inches(1.0)
    s.left_margin = Inches(1.2)
    s.right_margin = Inches(1.2)

style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(12)
style.paragraph_format.line_spacing = 1.5

# Title
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run('Paper Outline')
r.font.size = Pt(24); r.font.bold = True
r.font.color.rgb = RGBColor(0x1B, 0x2A, 0x4A)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run(
    'The Influence of Classroom Seating Position on Undergraduate Attention Distraction:\n'
    'A Questionnaire-Based Statistical Analysis'
)
r.font.size = Pt(14); r.font.color.rgb = RGBColor(0x2C, 0x6F, 0xAC)

doc.add_paragraph()
info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = info.add_run(
    'Authors: Jiexuan Ren, Hangxu Song, Quanyuanxi Chen, Tingyu Liu\n'
    'Group: Lunar Glow | College English IV | Class 6'
)
r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
doc.add_paragraph()

# Helpers
def h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text); r.font.size = Pt(18); r.font.bold = True
    r.font.color.rgb = RGBColor(0x1B, 0x2A, 0x4A)

def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text); r.font.size = Pt(14); r.font.bold = True
    r.font.color.rgb = RGBColor(0x2C, 0x6F, 0xAC)

def item(text, indent=0):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3 + indent * 0.3)
    r = p.add_run('\u2022 ' + text); r.font.size = Pt(12)

def note(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.6)
    r = p.add_run(text); r.font.size = Pt(11); r.font.italic = True
    r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

def data(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.6)
    r = p.add_run(text); r.font.size = Pt(11)

# ═══════════════════════════════════════════
h1('1. Abstract')
h2('Content to include:')
item('Research purpose: Investigate the relationship between classroom seating position and attention distraction')
item('Method: Cross-sectional questionnaire, N = 45, Pearson correlation + hierarchical regression + bootstrap mediation')
item('Key results: Seat composite -> distraction r = .330, p = .027; regression R-square = .301 (ns); all mediation paths non-significant')
item('Conclusion: Preliminary evidence; small N and self-report limit strong claims')
item('Keywords (5-6): classroom seating, attention distraction, Pearson correlation, multiple regression, mediation analysis, undergraduate students')
note('~150-200 words')
doc.add_paragraph()

# ═══════════════════════════════════════════
h1('2. Introduction')
h2('2.1 Background (1-2 paragraphs)')
item('Anecdotal belief: front-row students = attentive, back-row = distracted')
item('Chinese university context: large lecture halls (100+ students), fixed seating common')
item('Existing research focuses on grades/participation, not direct distraction measures')
item('Research gap identified: limited quantitative evidence on seat-distraction link')
note('Cite: Benedict & Hoag (2004); Perkins & Wieman (2005)')

h2('2.2 Research Questions (explicitly listed)')
item('RQ1: Is there a significant linear relationship between classroom seat position (distance, lateral angle) and self-reported attention distraction?')
item('RQ2: To what extent do seat characteristics predict distraction when controlling for individual covariates?')
item('RQ3: Does perceived influence of seat position mediate the seat-distraction relationship?')
note('These three RQs must be answered one-by-one in the Discussion section.')
doc.add_paragraph()

# ═══════════════════════════════════════════
h1('3. Literature Review')
h2('3.1 Classroom Seating & Academic Outcomes')
item('Levine et al. (1980): Front-center seating -> higher participation and grades')
item('Stires (1980): Environment vs. self-selection debate -- both matter, student characteristics dominate')
item('Benedict & Hoag (2004): Seating predicts grades in large economics lectures')
item('Perkins & Wieman (2005): Seat location predicts physics performance after controlling for prior ability')
item('Shernoff et al. (2017): Front-row students show higher behavioral engagement in large halls')
item('Will, Bischof & Kingstone (2020): Large-scale (N=1,364) -- seating distance predicts exam scores')

h2('3.2 Attention & Distraction in Educational Settings')
item('Wilson & Korn (2007): Student attention declines significantly after 10-15 minutes of lecture')
item('Bunce et al. (2010): Attention lapses occur every 3-4 minutes in 50-minute classes')
item('Smallwood & Schooler (2015): Mind-wandering occupies 30-50% of waking hours')
item('Wammes et al. (2019): Media multitasking and mind wandering are prevalent disengagement forms')
item('Kane et al. (2021): Individual differences in task-unrelated thought across N=851 students')

h2('3.3 Research Gap Summary')
item('Few studies directly link physical seat location to quantitative distraction duration')
item('This study fills this gap using self-reported distraction as the primary dependent variable')
note('~500-700 words total')
doc.add_paragraph()

# ═══════════════════════════════════════════
h1('4. Method')
h2('4.1 Participants')
item('N = 45 participants (33 male / 12 female, 73.3% / 26.7%)')
item('Range: freshmen through graduate students, multiple Chinese universities')
item('Convenience sampling via WeChat/QQ groups and social media')
item('Voluntary participation with informed consent; fully anonymous')

h2('4.2 Research Instrument')
item('Self-designed 20-item questionnaire via Wenjuanxing platform')
item('Five sections: (a) demographics, (b) seating choices, (c) seat selection reasons, (d) attention distraction, (e) covariates')
item('DV: Attention distraction total on a 5-point ordinal scale (1 = <1 min to 5 = >30 min per 45-50 min class)')
item('IVs: Seat distance (1=Front, 3=Back); Lateral position (1=Center, 3=Edge); Seat composite = distance + lateral (2=Best, 6=Worst)')
item('Covariates: Course interest, exam type, peer slacking, teacher mobility, number of distraction factors')
note('IMPORTANT: Respondents selecting "No preference" for seat distance (n=5 excluded) or lateral position (n=4 excluded) were excluded from those specific analyses. Valid n = 40 for distance, n = 41 for lateral.')

h2('4.3 Procedure')
item('Data collected over 3 days (May 13-15, 2026)')
item('Shareable link and QR code distributed via social media and messaging apps')
item('No personally identifiable information collected beyond IP addresses')

h2('4.4 Data Analysis')
item('(1) Pearson correlation analysis -- pairwise associations between all key variables, two-tailed, alpha = .05')
item('(2) Hierarchical multiple regression -- three nested models, listwise deletion (n=15 complete cases)')
item('    Model 1: seat characteristics only; Model 2: add perceived influence; Model 3: add all covariates')
item('(3) Bootstrap mediation analysis -- three models, 5,000 resamples, percentile confidence intervals')
item('Software: Python 3.13 (pandas, scipy.stats, statsmodels)')
note('Cite: Preacher & Hayes (2004) for mediation method; Hair et al. (2010) for regression sample size guidelines; Norman (2010) for Likert-as-continuous justification')
doc.add_paragraph()

# ═══════════════════════════════════════════
h1('5. Results')
h2('5.1 Descriptive Statistics')
data('Mean distraction total = 4.00 (SD = 1.00) --> average student distracted 16-30 min per class')
data('40% of respondents (n = 18) reported >30 min distraction (maximum category)')
data('Mean seat distance = 2.18 (SD = 0.68); Mean lateral position = 2.17 (SD = 0.83)')
data('Mean course interest = 3.53 / 4 (SD = 0.70); Mean participation = 1.16 / 2')
note('[Insert Table 1: Descriptive Statistics -- see table_desc.tex]')

h2('5.2 Pearson Correlation Analysis')
data('Significant correlations:')
data('  Seat Composite -> Distraction Total: r(43) = .330, p = .027 *')
data('  Lateral Position -> Distraction Total: r(39) = .322, p = .040 *')
data('  Distraction Duration -> Distraction Total: r(43) = .663, p < .001 ***')
data('  Seat Distance -> Perceived Influence (Distance): r(38) = -.352, p = .026 *')
data('Non-significant: Perceived Influence -> Distraction Total: r(43) = -.080, p = .600')
note('[Insert Table 2: Full Pearson correlation matrix -- see table_corr.tex]')

h2('5.3 Hierarchical Multiple Regression')
data('Model 1 (Seat only): R-square = .301, F(2, 12) = 2.58, p = .117 (ns)')
data('Model 2 (+ Perceived influence): R-square = .331, delta R-square = .030')
data('Model 3 (+ All covariates): R-square = .601, F(9, 5) = 0.84, p = .616 (ns)')
data('  Adjusted R-square = -.117 (negative!) --> severe overfitting')
data('  Only n = 15 complete cases after listwise deletion')
data('  Cases-to-predictors ratio = 1.67:1 (minimum 10:1 recommended by Hair et al., 2010)')
note('[Insert Table 3: Hierarchical regression results -- see table_reg.tex]')

h2('5.4 Bootstrap Mediation Analysis')
data('Model 1: Seat Distance -> Influence(Dist) -> Distraction:')
data('  Indirect effect (ab) = 0.0099, 95% CI [-0.1565, 0.2372] --> NOT significant')
data('Model 2: Lateral Position -> Influence(Lat) -> Distraction:')
data('  Indirect effect (ab) = 0.0501, 95% CI [-0.0371, 0.2103] --> NOT significant')
data('Model 3: Seat Composite -> Influence(Avg) -> Distraction:')
data('  Indirect effect (ab) = 0.0202, 95% CI [-0.0482, 0.1450] --> NOT significant')
data('All 95% bootstrap CIs include zero --> no significant indirect effects detected')
note('[Insert Table 4: Bootstrap mediation results -- see table_med.tex]')
doc.add_paragraph()

# ═══════════════════════════════════════════
h1('6. Discussion')
h2('6.1 Summary of Key Findings')
item('Statistically significant bivariate correlations provide preliminary evidence for seat-distraction link')
item('Students in worse seating positions (farther back, more lateral) report significantly more distraction')
item('However: regression and mediation analyses non-significant (attributed to low statistical power, n=15)')
item('40% of students distracted >30 min per class --> distraction appears normative in university settings')

h2('6.2 Comparison with Previous Literature')
item('Correlational findings align with Benedict & Hoag (2004), Perkins & Wieman (2005), Shernoff et al. (2017)')
item('Extends prior work by using quantitative distraction duration (rather than grades) as the outcome variable')
item('Negative correlation between seat distance and perceived influence (r = -.352*) is novel -- possible rationalization effect')
item('Self-selection debate (Stires, 1980) remains unresolved in this dataset')

h2('6.3 Limitations (MUST be comprehensive -- this is the most important subsection)')
item('(1) Small sample size: N = 45 for correlations is marginal; n = 15 for regression is severely underpowered. The negative adjusted R-square confirms overfitting. All non-significant regression/mediation results should be interpreted as inconclusive, not as evidence of null effects.')
item('(2) Self-report measurement: All variables measured via a single questionnaire --> common method bias (Podsakoff et al., 2003). Attention distraction is particularly susceptible to recall bias.')
item('(3) Cross-sectional design: Cannot establish causal direction. Observed seat-distraction correlation may reflect self-selection (distractible students choosing rear/peripheral seats).')
item('(4) Ordinal treatment: Likert-type items (5-point scale) treated as interval-level for parametric analysis. While common practice (Norman, 2010), this may attenuate correlations.')
item('(5) Convenience sampling: Limited generalizability beyond the sampled university population.')

h2('6.4 Implications')
item('Preliminary support for the intuitive "front-and-center" seating recommendation')
item('Educators may consider encouraging students to sit closer to the front -- but formal policy requires stronger evidence')
item('This study serves primarily as a methodological pilot')

h2('6.5 Future Directions')
item('Larger samples: N > 200 for adequate power in multivariate analyses (Hair et al., 2010)')
item('Objective attention measures: classroom observation, eye-tracking, experience sampling methods')
item('Longitudinal or experimental designs to establish causality (e.g., random seat assignment)')
item('Multi-site replication across different university types and classroom configurations')
doc.add_paragraph()

# ═══════════════════════════════════════════
h1('7. Conclusion')
item('Brief restatement: significant bivariate correlation between unfavorable seating and greater distraction (r = .33*)')
item('Acknowledge that regression and mediation analyses were underpowered and inconclusive')
item('Emphasize that adequate sample size is critical in survey-based classroom research')
item('This study functions as a methodological pilot demonstrating feasibility while highlighting key limitations')
note('~100-150 words. No new information beyond what was already presented.')
doc.add_paragraph()

# ═══════════════════════════════════════════
h1('8. References')
item('Minimum 9 references in APA 7th format')
item('Key references:')
data('Benedict, M. E., & Hoag, J. (2004). Seating location in large lectures: Are seating preferences or location related to course performance? Journal of Economic Education, 35(3), 215-231.')
data('Hair, J. F., Black, W. C., Babin, B. J., & Anderson, R. E. (2010). Multivariate data analysis (7th ed.). Pearson.')
data('Levine, D. W., O\'Neal, E. C., Garwood, S. G., & McDonald, P. J. (1980). Classroom ecology: The effects of seating position on grades and participation. Personality and Social Psychology Bulletin, 6(3), 409-412.')
data('Norman, G. (2010). Likert scales, levels of measurement and the "laws" of statistics. Advances in Health Sciences Education, 15(5), 625-632.')
data('Perkins, K. K., & Wieman, C. E. (2005). The surprising impact of seat location on student performance. The Physics Teacher, 43(1), 30-33.')
data('Podsakoff, P. M., MacKenzie, S. B., Lee, J. Y., & Podsakoff, N. P. (2003). Common method biases in behavioral research. Journal of Applied Psychology, 88(5), 879-903.')
data('Preacher, K. J., & Hayes, A. F. (2004). SPSS and SAS procedures for estimating indirect effects in simple mediation models. Behavior Research Methods, Instruments, & Computers, 36(4), 717-731.')
data('Shernoff, D. J., Sannella, A. J., Schorr, R. Y., Sanchez-Wall, L., Ruzek, E. A., Sinha, S., & Bressler, D. M. (2017). Separate worlds: The influence of seating location on student engagement. Journal of Environmental Psychology, 49, 130-140.')
data('Stires, L. (1980). Classroom seating location, student grades, and attitudes: Environment or self-selection? Environment and Behavior, 12(2), 241-254.')
data('Will, P., Bischof, W. F., & Kingstone, A. (2020). The impact of classroom seating location and computer use on student academic performance. PLOS ONE, 15(8), e0236131.')
doc.add_paragraph()

# ═══════════════════════════════════════════
h1('9. Contribution Statement')
item('Jiexuan Ren: Questionnaire design, Python statistical programming, data cleaning and encoding')
item('Hangxu Song: Data analysis, hierarchical regression modeling, Pearson correlation analysis')
item('Quanyuanxi Chen: Literature review, results verification, English language proofreading')
item('Tingyu Liu: Literature review, LaTeX report compilation, presentation slide design')
item('All members: Questionnaire distribution (~15 valid responses each, 3-day collection period)')
doc.add_paragraph()

# ═══════════════════════════════════════════
h1('10. Appendices (Optional)')
item('Appendix A: Full questionnaire items (20 items, English translation)')
item('Appendix B: Python analysis script documentation (analyze_v2.py)')
item('Appendix C: Raw descriptive statistics by gender and grade subgroups')

# ── Save ──
out = r'E:\aiworkspace\大学英语作业\论文大纲.docx'
doc.save(out)
print(f'Saved: {out}')
