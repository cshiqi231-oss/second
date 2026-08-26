#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate speech scripts for 4-part research presentation (~10 min total)."""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.2)
    section.right_margin = Inches(1.2)

style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(12)
style.paragraph_format.line_spacing = 1.5

# ── Title Page ──
doc.add_paragraph()
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run('Presentation Speech Scripts')
run.font.size = Pt(24); run.font.bold = True
run.font.color.rgb = RGBColor(0x1B, 0x2A, 0x4A)

doc.add_paragraph()
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run('Classroom Seating Position & Undergraduate Attention Distraction')
run.font.size = Pt(16); run.font.color.rgb = RGBColor(0x2C, 0x6F, 0xAC)

doc.add_paragraph()
info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = info.add_run(
    'Jiexuan Ren, Hangxu Song, Quanyuanxi Chen, Tingyu Liu\n'
    'Group: Lunar Glow  |  College English IV  |  Class 6\n'
    'June 2026  |  Total Duration: ~10 minutes'
)
run.font.size = Pt(12); run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

doc.add_page_break()

def hdr(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text); r.font.size = Pt(16); r.font.bold = True
    r.font.color.rgb = RGBColor(0x1B, 0x2A, 0x4A)

def tim(text):
    p = doc.add_paragraph()
    r = p.add_run(text); r.font.size = Pt(11); r.font.italic = True
    r.font.color.rgb = RGBColor(0x88, 0x99, 0xAA)

def cue(text):
    p = doc.add_paragraph()
    r = p.add_run(text); r.font.size = Pt(11); r.font.bold = True
    r.font.color.rgb = RGBColor(0x2C, 0x6F, 0xAC)

def spk(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.8
    r = p.add_run(text); r.font.size = Pt(12)

# ═══════════════ PART 1 (~2.5 min, ~310 words) ═══════════════
hdr('PART 1 \u2014 Title, Introduction & Research Questions')
tim('[~2.5 min | Slides 1\u20133]')
doc.add_paragraph()

cue('[Slide 1 \u2192 Title]')
spk(
    "Good morning, everyone. Our group, Lunar Glow from Class 6, is pleased to present our research: "
    "\u201cThe Influence of Classroom Seating Position on Undergraduate Attention Distraction.\u201d "
    "I\u2019m joined by Jiexuan, Hangxu, and Quanyuanxi. We\u2019ll cover four parts: introduction and research questions, "
    "literature review, methods, and finally results with discussion."
)

cue('[Slide 2 \u2192 Research Background]')
spk(
    "We all know the belief: front-row students pay attention, back-row students zone out. "
    "But how much of this is backed by data? Surprisingly, there isn\u2019t much quantitative research \u2014 "
    "especially in Chinese universities, where hundred-plus-seat lecture halls are standard. "
    "Most existing studies look at grades or participation, not direct distraction measures. "
    "We saw this gap and designed a questionnaire to investigate it directly."
)

cue('[Slide 3 \u2192 Research Questions]')
spk(
    "We asked three questions. First: is there a statistically significant relationship "
    "between where you sit \u2014 distance and lateral position \u2014 and how distracted you get? "
    "Second: when controlling for covariates like course interest or peer behavior, does seat position still predict distraction? "
    "Third: does students\u2019 perceived influence of their seat mediate the seat-distraction relationship? "
    "With these in mind, let me hand over for the literature review."
)

doc.add_page_break()

# ═══════════════ PART 2 (~2 min, ~260 words) ═══════════════
hdr('PART 2 \u2014 Literature Review')
tim('[~2 min | Slides 4\u20135]')
doc.add_paragraph()

cue('[Slide 4 \u2192 Seating & Academic Outcomes]')
spk(
    "Thanks. Let\u2019s look at previous research. Classic studies by Levine in 1980 and Stires in 1980 "
    "established the pattern: front-and-center students participate more and earn higher grades. "
    "Benedict and Hoag\u2019s 2004 study confirmed this in large economics lectures. "
    "Shernoff and colleagues in 2017 found front-row students show higher behavioral engagement "
    "even in very large halls. And a large-scale 2020 study by Will and colleagues \u2014 "
    "over thirteen hundred students \u2014 showed seating distance predicts exam scores."
    "\n\nBut there\u2019s a debate: environment versus self-selection. "
    "Stires argued both matter, but student characteristics play a bigger role. "
    "Motivated students may simply choose better seats. This causality question remains unresolved."
)

cue('[Slide 5 \u2192 Attention & Distraction]')
spk(
    "On attention: Wilson and Korn showed attention drops after 10 to 15 minutes of lecture. "
    "Bunce and colleagues found students report lapses every 3 to 4 minutes. "
    "Smallwood and Schooler\u2019s work shows mind-wandering occupies 30 to 50 percent of waking hours. "
    "Yet very few studies directly connect specific seat positions to quantitative distraction measures. "
    "That\u2019s the gap we\u2019re addressing. Our teammate will now explain our methods."
)

doc.add_page_break()

# ═══════════════ PART 3 (~2 min, ~270 words) ═══════════════
hdr('PART 3 \u2014 Research Methods')
tim('[~2 min | Slides 6\u20137]')
doc.add_paragraph()

cue('[Slide 6 \u2192 Participants & Procedure]')
spk(
    "Here\u2019s our methodology. We used a cross-sectional questionnaire with 45 participants \u2014 "
    "33 male, 12 female \u2014 from freshmen to graduate students across multiple universities. "
    "We distributed the survey via WeChat, QQ, and social media over three days in May 2026."
    "\n\nWe designed a 20-item questionnaire on the Wenjuanxing platform, covering five sections: "
    "demographics, seating choices, reasons for seat selection, self-reported distraction, and covariates. "
    "Attention distraction was defined as total time per class spent on non-course-related activities \u2014 "
    "phones, chatting, daydreaming, or other assignments. Participation was voluntary and anonymous."
)

cue('[Slide 7 \u2192 Measures & Analysis]')
spk(
    "Independent variables: seat distance from front to back, lateral position from center to edge, "
    "and a composite score combining both. The dependent variable was self-reported distraction "
    "on a 5-point scale from less than one minute to over 30 minutes per class. "
    "Covariates included course interest, peer slacking, teacher mobility, and distraction factors."
    "\n\nWe ran three analyses. Pearson correlations for pairwise associations. "
    "Hierarchical multiple regression with three nested models. "
    "And bootstrap mediation with 5,000 resamples, following Preacher and Hayes. "
    "Alpha was set at point-zero-five. Now, the results."
)

doc.add_page_break()

# ═══════════════ PART 4 (~3.5 min, ~460 words) ═══════════════
hdr('PART 4 \u2014 Results, Discussion & Conclusions')
tim('[~3.5 min | Slides 8\u201312]')
doc.add_paragraph()

cue('[Slide 8 \u2192 Descriptive & Correlations]')
spk(
    "The descriptive picture is striking. Mean distraction was 4.0 out of 5 \u2014 "
    "16 to 30 minutes per class. Forty percent reported over 30 minutes. "
    "Distraction is the norm, not the exception."
    "\n\nTwo correlations were significant. Seat composite correlated with distraction: "
    "r equals point-three-three-zero, p equals point-zero-two-seven. "
    "Lateral position alone: r equals point-three-two-two, p equals point-zero-four-zero. "
    "Interpretation: farther back and further to the sides means more distraction."
    "\n\nOne counterintuitive finding: seat distance correlated negatively with perceived influence \u2014 "
    "r equals negative point-three-five-two. Students sitting farther away thought their seat mattered less. "
    "Yet perceived influence did not correlate with actual distraction. Beliefs don\u2019t match reality."
)

cue('[Slide 9 \u2192 Regression]')
spk(
    "For regression, a major caveat: only 15 complete cases remained after listwise deletion. "
    "Model 1, seat only, explained 30 percent of variance but wasn\u2019t significant \u2014 "
    "p equals point-one-one-seven. Adding perceived influence in Model 2 barely changed anything. "
    "Model 3, with nine predictors, had a negative adjusted R-squared of negative point-one-one-seven \u2014 "
    "classic overfitting. The cases-to-predictors ratio was just one-point-six-seven to one, "
    "far below the recommended ten to one. These null results are inconclusive, not definitive."
)

cue('[Slide 10 \u2192 Mediation]')
spk(
    "Mediation tells the same story. Across three models testing whether perceived influence mediates "
    "the seat-distraction relationship, all 95 percent bootstrap confidence intervals included zero. "
    "Indirect effects were negligible \u2014 no significant mediation was detected. "
    "But with only 45 participants, our power to detect such effects was very limited."
)

cue('[Slide 11 \u2192 Discussion & Conclusions]')
spk(
    "So what can we conclude? The significant correlations provide preliminary evidence "
    "that worse seating is associated with greater distraction \u2014 consistent with intuition and prior literature."
    "\n\nBut limitations are substantial: small sample, self-report only, cross-sectional design preventing causal claims, "
    "and ordinal items treated as continuous. The null regression and mediation findings are inconclusive."
    "\n\nThe practical takeaway: encouraging front-and-center seating may help, "
    "but strong claims require larger studies with objective measures. "
    "Future research should target N over 200, use observation or eye-tracking, "
    "and adopt longitudinal or experimental designs. Our study is a methodological pilot \u2014 "
    "it shows feasibility while underscoring the importance of adequate sample size."
)

cue('[Slide 12 \u2192 References & Division]')
spk(
    "Our references span classic seating studies from the 1980s to recent attention research. "
    "Statistical methods followed Preacher and Hayes for mediation and Hair and colleagues for regression diagnostics."
    "\n\nAll four members distributed the questionnaire, collecting about 15 responses each. "
    "Jiexuan handled statistical programming and data cleaning. Hangxu conducted regression and correlation analysis. "
    "Quanyuanxi contributed to literature review, verification, and proofreading. "
    "I worked on literature review, LaTeX compilation, and this presentation."
    "\n\nThank you for your attention. We\u2019re happy to take questions."
)

# ── Save ──
output_path = r'E:\aiworkspace\大学英语作业\speech_scripts.docx'
doc.save(output_path)
print(f'Speech scripts saved to: {output_path}')
