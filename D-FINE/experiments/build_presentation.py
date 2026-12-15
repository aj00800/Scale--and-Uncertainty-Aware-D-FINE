"""
Final, ultra-clean, minimal 13-slide 16:9 PowerPoint presentation (.pptx):
- Crisp, low-wording Keynote-style design with generous whitespace.
- Full forms used everywhere.
- Exact dark-themed code references (Where, How, Effect) for all 3 extensions.
- Clear Before-and-After photos and measured charts.
- No per-member role assignments; lists group roll numbers cleanly.

Output: d:/Desktop/ANN-PROJECT/D-FINE_Project_Presentation.pptx
"""

import json
import os
from PIL import Image as PILImage
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
FIG = os.path.join(HERE, "figures")
OUT_PPTX = os.path.abspath(os.path.join(HERE, "..", "..", "D-FINE_Project_Presentation.pptx"))

ext23 = json.load(open(os.path.join(RES, "ext23_results.json")))
ext1 = json.load(open(os.path.join(RES, "ext1_results.json")))
b = ext23["baseline"]
wa = ext1["weight_analysis"]
vm, em = ext1["vanilla"]["metrics"], ext1["ext1"]["metrics"]
e2 = ext23["ext2"]
e3 = ext23["ext3"]

# Minimal Keynote Palette
MIDNIGHT = RGBColor(0x0B, 0x13, 0x2B)
COBALT = RGBColor(0x1D, 0x4E, 0xD8)
SKY = RGBColor(0x38, 0xBD, 0xF8)
EMERALD = RGBColor(0x04, 0x78, 0x57)
AMBER = RGBColor(0xC2, 0x41, 0x0C)
CRIMSON = RGBColor(0xDC, 0x26, 0x26)
INK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x64, 0x74, 0x8B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SURFACE = RGBColor(0xF8, 0xFA, 0xFC)
LINE = RGBColor(0xE2, 0xE8, 0xF0)

TINT_BLUE = RGBColor(0xEF, 0xF6, 0xFF)
TINT_GREEN = RGBColor(0xEC, 0xFD, 0xF5)
TINT_AMBER = RGBColor(0xFF, 0xF7, 0xED)
TINT_RED = RGBColor(0xFE, 0xF2, 0xF2)

CODE_BG = RGBColor(0x0F, 0x17, 0x2A)
CODE_TOP = RGBColor(0x1E, 0x29, 0x3B)
CODE_FG = RGBColor(0xF1, 0xF5, 0xF9)
CODE_CMT = RGBColor(0x94, 0xA3, 0xB8)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
TOTAL = 13


def bg(slide, col=WHITE):
    f = slide.background.fill
    f.solid(); f.fore_color.rgb = col


def notes(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt


def header(slide, tag, title, num):
    bg(slide, WHITE)
    # Clean top hairline accent
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid(); bar.fill.fore_color.rgb = COBALT; bar.line.fill.background()

    # Small uppercase tag
    tg = slide.shapes.add_textbox(Inches(0.65), Inches(0.24), Inches(6.0), Inches(0.26))
    tp = tg.text_frame.paragraphs[0]
    tp.text = tag.upper()
    tp.font.name = "Calibri"; tp.font.size = Pt(10.5); tp.font.bold = True; tp.font.color.rgb = COBALT

    # Bold clean title
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.50), Inches(11.8), Inches(0.58))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Calibri"; p.font.size = Pt(30); p.font.bold = True; p.font.color.rgb = MIDNIGHT

    # Subtle divider
    ln = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.16), Inches(12.03), Inches(0.015))
    ln.fill.solid(); ln.fill.fore_color.rgb = LINE; ln.line.fill.background()

    # Minimal footer
    ft = slide.shapes.add_textbox(Inches(0.65), Inches(7.14), Inches(9.0), Inches(0.25))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "Scale-Aware and Uncertainty-Aware Object Detection   •   bscs23177  |  bscs23136  |  bscs23183"
    fp.font.name = "Calibri"; fp.font.size = Pt(9.5); fp.font.color.rgb = MUTED

    pg = slide.shapes.add_textbox(Inches(11.6), Inches(7.14), Inches(1.08), Inches(0.25))
    pp = pg.text_frame.paragraphs[0]
    pp.text = f"{num} / {TOTAL}"
    pp.alignment = PP_ALIGN.RIGHT
    pp.font.name = "Calibri"; pp.font.size = Pt(10); pp.font.bold = True; pp.font.color.rgb = MIDNIGHT


def card(slide, x, y, w, h, title, items, fill=SURFACE, accent=COBALT, badge=None, title_pt=17, body_pt=14.5):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.05
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = LINE; sh.line.width = Pt(1.0)

    # Top accent bar inside card
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 0.20), Inches(y), Inches(w - 0.40), Inches(0.06))
    top_bar.fill.solid(); top_bar.fill.fore_color.rgb = accent; top_bar.line.fill.background()

    y_off = 0.24
    if badge:
        ov = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.25), Inches(y + 0.22), Inches(0.50), Inches(0.50))
        ov.fill.solid(); ov.fill.fore_color.rgb = accent; ov.line.fill.background()
        op = ov.text_frame.paragraphs[0]
        op.text = badge; op.alignment = PP_ALIGN.CENTER
        op.font.name = "Calibri"; op.font.size = Pt(15); op.font.bold = True; op.font.color.rgb = WHITE
        y_off = 0.85

    tb = slide.shapes.add_textbox(Inches(x + 0.26), Inches(y + y_off), Inches(w - 0.52), Inches(h - y_off - 0.16))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Calibri"; p0.font.size = Pt(title_pt); p0.font.bold = True; p0.font.color.rgb = MIDNIGHT
    p0.space_after = Pt(10)

    for it in items:
        p = tf.add_paragraph()
        p.text = f"•  {it}"
        p.font.name = "Calibri"; p.font.size = Pt(body_pt); p.font.color.rgb = INK
        p.space_after = Pt(7)


def code_box(slide, x, y, w, h, filename, lines, pt=11.5):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.04
    sh.fill.solid(); sh.fill.fore_color.rgb = CODE_BG
    sh.line.fill.background()

    hb = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.44))
    hb.fill.solid(); hb.fill.fore_color.rgb = CODE_TOP; hb.line.fill.background()
    hp = hb.text_frame.paragraphs[0]
    hp.text = f"   {filename}"
    hp.font.name = "Consolas"; hp.font.size = Pt(11); hp.font.bold = True; hp.font.color.rgb = SKY

    tb = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.56), Inches(w - 0.44), Inches(h - 0.68))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln
        p.font.name = "Consolas"; p.font.size = Pt(pt)
        if ln.strip().startswith("#"):
            p.font.color.rgb = CODE_CMT
        elif ln.strip().startswith(("def ", "if ", "elif ", "return ")):
            p.font.color.rgb = SKY
        else:
            p.font.color.rgb = CODE_FG
        p.space_after = Pt(3.5)


def kpi(slide, x, y, w, h, val, label, accent=COBALT, fill=TINT_BLUE):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.10
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = accent; sh.line.width = Pt(1.2)
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p1 = tf.paragraphs[0]
    p1.text = val; p1.alignment = PP_ALIGN.CENTER
    p1.font.name = "Calibri"; p1.font.size = Pt(28); p1.font.bold = True; p1.font.color.rgb = accent
    p2 = tf.add_paragraph()
    p2.text = label; p2.alignment = PP_ALIGN.CENTER
    p2.font.name = "Calibri"; p2.font.size = Pt(12); p2.font.color.rgb = INK


def img(slide, name, x, y, mw, mh):
    path = os.path.join(FIG, name)
    with PILImage.open(path) as im:
        iw, ih = im.size
    r = iw / ih
    w, h = mw, mw / r
    if h > mh:
        h = mh; w = h * r
    slide.shapes.add_picture(path, Inches(x + (mw - w) / 2), Inches(y + (mh - h) / 2), width=Inches(w), height=Inches(h))


def tbl(slide, x, y, w, h, headers, rows, hi=None, pt=11.5):
    hi = set(hi or [])
    sh = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    t = sh.table
    for c, hd in enumerate(headers):
        cell = t.cell(0, c)
        cell.fill.solid(); cell.fill.fore_color.rgb = MIDNIGHT
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = str(hd); p.font.name = "Calibri"; p.font.size = Pt(pt); p.font.bold = True; p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
    for r_i, row in enumerate(rows):
        is_hi = r_i in hi
        bgc = TINT_GREEN if is_hi else (WHITE if r_i % 2 == 0 else SURFACE)
        for c, val in enumerate(row):
            cell = t.cell(r_i + 1, c)
            cell.fill.solid(); cell.fill.fore_color.rgb = bgc
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val); p.font.name = "Calibri"; p.font.size = Pt(pt)
            p.font.bold = is_hi or (c == 0)
            p.font.color.rgb = EMERALD if is_hi else INK
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER


# =============================================================================
# SLIDE 1: TITLE SLIDE
# =============================================================================
s1 = prs.slides.add_slide(BLANK)
bg(s1, MIDNIGHT)

# Sleek vertical blue stripe
st = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.22), Inches(7.5))
st.fill.solid(); st.fill.fore_color.rgb = COBALT; st.line.fill.background()

# Course tag
tg = s1.shapes.add_textbox(Inches(1.0), Inches(1.35), Inches(9.0), Inches(0.4))
tp = tg.text_frame.paragraphs[0]
tp.text = "ARTIFICIAL NEURAL NETWORKS   •   COURSE PROJECT PRESENTATION"
tp.font.name = "Calibri"; tp.font.size = Pt(13); tp.font.bold = True; tp.font.color.rgb = SKY

# Main Title
tb = s1.shapes.add_textbox(Inches(1.0), Inches(1.95), Inches(11.3), Inches(2.2))
tf = tb.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Scale-Aware and Uncertainty-Aware\nReal-Time Object Detection"
p.font.name = "Calibri"; p.font.size = Pt(46); p.font.bold = True; p.font.color.rgb = WHITE

# Short Subtitle
sb = s1.shapes.add_textbox(Inches(1.0), Inches(4.25), Inches(11.0), Inches(0.9))
sp = sb.text_frame.paragraphs[0]
sp.text = "Extending Detection with Fine-grained Distribution Refinement (2025)"
sp.font.name = "Calibri"; sp.font.size = Pt(19); sp.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

# Group roll numbers bar
gb = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(5.60), Inches(7.4), Inches(0.75))
gb.adjustments[0] = 0.2
gb.fill.solid(); gb.fill.fore_color.rgb = CODE_TOP; gb.line.color.rgb = COBALT
gp = gb.text_frame.paragraphs[0]
gp.text = "   Group Members:   bscs23177   •   bscs23136   •   bscs23183"
gp.font.name = "Calibri"; gp.font.size = Pt(17); gp.font.bold = True; gp.font.color.rgb = WHITE

notes(s1, "Welcome everyone. Today we present our course project: Scale-Aware and Uncertainty-Aware Real-Time Object Detection, built on the 2025 D-FINE model.")


# =============================================================================
# SLIDE 2: PROJECT IDEA
# =============================================================================
s2 = prs.slides.add_slide(BLANK)
header(s2, "Project Idea", "From Four Raw Numbers to Probability Histograms", 2)

card(s2, 0.65, 1.50, 5.80, 2.35, "Traditional Detectors", [
    "Predict only 4 raw box numbers (x, y, width, height).",
    "Cannot tell if a box edge is sharp or uncertain.",
], fill=SURFACE, accent=MUTED, title_pt=18, body_pt=15)

card(s2, 6.88, 1.50, 5.80, 2.35, "D-FINE (Our Base Model — 4 Million Parameters)", [
    "Predicts a 33-bin probability histogram for each edge.",
    "Sharpens histograms across 3 decoder layers.",
], fill=TINT_BLUE, accent=COBALT, title_pt=18, body_pt=15)

card(s2, 0.65, 4.18, 12.03, 2.55, "Our Three Extensions (Under 80 Lines of PyTorch)", [
    "Extension 1 (Training): Boost learning weight on tiny objects.",
    "Extension 2 (Speed): Stop early on easy images using histogram entropy (no retraining).",
    "Extension 3 (Ranking): Blend class score with edge sharpness (no retraining).",
], fill=TINT_GREEN, accent=EMERALD, title_pt=18, body_pt=15)

notes(s2, "Standard detectors predict 4 fixed numbers. D-FINE predicts 33-bin edge probability histograms across 3 decoder layers. We use those histograms for three simple extensions: small-object weighting, early exit, and confidence calibration.")


# =============================================================================
# SLIDE 3: PROBLEM STATEMENT
# =============================================================================
s3 = prs.slides.add_slide(BLANK)
header(s3, "Problem Statement", "Three Weaknesses in the Original Model", 3)

card(s3, 0.65, 1.65, 3.78, 5.05, "Small Objects Ignored", [
    "All objects get equal 1.00× loss weight.",
    "A 2-pixel shift ruins tiny boxes but barely affects large cars.",
], fill=TINT_AMBER, accent=AMBER, badge="01", title_pt=18, body_pt=15)

card(s3, 4.78, 1.65, 3.78, 5.05, "Wasted Decoder Layers", [
    "Always runs all 3 layers on every frame.",
    "Easy scenes finish at Layer 1, wasting compute.",
], fill=TINT_RED, accent=CRIMSON, badge="02", title_pt=18, body_pt=15)

card(s3, 8.90, 1.65, 3.78, 5.05, "Blurry Boxes Rank High", [
    "Boxes ranked only by class score.",
    "Occluded objects with flat histograms cause false alarms.",
], fill=TINT_BLUE, accent=COBALT, badge="03", title_pt=18, body_pt=15)

notes(s3, "Three simple problems: equal weights hurt small objects, running all 3 layers wastes time on easy frames, and class-only ranking ignores flat, uncertain edge histograms.")


# =============================================================================
# SLIDE 4: MOTIVATION
# =============================================================================
s4 = prs.slides.add_slide(BLANK)
header(s4, "Motivation", "Why This Project Matters in Practice", 4)

card(s4, 0.65, 1.65, 5.80, 2.35, "Drones and Security Cameras", [
    "Must detect tiny distant pedestrians and vehicles reliably.",
], fill=SURFACE, accent=AMBER, title_pt=17, body_pt=15)

card(s4, 6.88, 1.65, 5.80, 2.35, "Everyday Edge Hardware", [
    "Adaptive early exit speeds up standard Central Processing Units.",
], fill=SURFACE, accent=CRIMSON, title_pt=17, body_pt=15)

card(s4, 0.65, 4.30, 5.80, 2.35, "Reliable Confidence Scores", [
    "Safety systems need scores that reflect box sharpness.",
], fill=SURFACE, accent=COBALT, title_pt=17, body_pt=15)

card(s4, 6.88, 4.30, 5.80, 2.35, "Built-In Histograms", [
    "D-FINE already outputs edge distributions — zero extra backbone cost.",
], fill=TINT_GREEN, accent=EMERALD, title_pt=17, body_pt=15)

notes(s4, "Real-world vision systems need accurate tiny-object detection, fast speed on modest hardware, and trustworthy scores — and D-FINE gives us the histograms for free.")


# =============================================================================
# SLIDE 5: OBJECTIVES AND EXPECTED OUTCOMES
# =============================================================================
s5 = prs.slides.add_slide(BLANK)
header(s5, "Objectives", "Objectives and Expected Outcomes", 5)

tbl(
    s5, 0.65, 1.55, 12.03, 3.55,
    ["Objective", "File Modified", "Retraining?", "Expected Outcome"],
    [
        ["1. Boost tiny-object training", "dfine_criterion.py", "Yes", "Higher small-object gradient share and Average Precision"],
        ["2. Skip extra layers on easy images", "dfine_decoder.py", "No", "Faster decoder with controllable accuracy trade-off"],
        ["3. Suppress blurry detections", "postprocessor.py", "No", "Higher per-scale Average Precision via sharpness fusion"],
    ],
    hi=[0, 1, 2], pt=13.5,
)

kpi(s5, 0.65, 5.45, 3.78, 1.30, "3 Files", "Only 3 Files Touched", accent=COBALT, fill=TINT_BLUE)
kpi(s5, 4.78, 5.45, 3.78, 1.30, "500 Images", "3,816 Real Test Objects", accent=MIDNIGHT, fill=SURFACE)
kpi(s5, 8.90, 5.45, 3.78, 1.30, "100% Modular", "Every Extension Toggles Off", accent=EMERALD, fill=TINT_GREEN)

notes(s5, "Three crisp objectives, tested fairly on 500 Common Objects in Context images containing 3,816 labeled objects.")


# =============================================================================
# SLIDE 6: METHODOLOGY — ARCHITECTURE
# =============================================================================
s6 = prs.slides.add_slide(BLANK)
header(s6, "Methodology", "System Architecture and Extension Hook Points", 6)
img(s6, "fig_architecture.png", 0.55, 1.35, 12.23, 5.55)

notes(s6, "Here is the complete D-FINE-Nano pipeline and the exact three places where our extensions hook in: training loss, decoder layers, and post-processor.")


# =============================================================================
# SLIDE 7: EXTENSION 1 — CODE
# =============================================================================
s7 = prs.slides.add_slide(BLANK)
header(s7, "Extension 1  •  Code", "Scale-Aware Loss: Where and How We Changed It", 7)

code_box(s7, 0.65, 1.55, 6.65, 5.15, "src/zoo/dfine/dfine_criterion.py", [
    "# 1. Scale multiplier from normalized box area",
    "def _scale_aware_weight(self, target_boxes):",
    "    area = target_boxes[:, 2] * target_boxes[:, 3]",
    "    return 1.0 + self.scale_aware_alpha * torch.exp(-area / 0.05)",
    "",
    "# 2. Applied in loss_local() to both losses",
    "weight_fgl = weight_targets * w_scale_expanded",
    "weight_ddf = weight_targets_local * w_scale_ddf",
], pt=11.5)

card(s7, 7.60, 1.55, 5.08, 1.52, "Where", [
    "DFINECriterion (dfine_criterion.py, ~25 lines).",
], fill=SURFACE, accent=AMBER, title_pt=16, body_pt=14)

card(s7, 7.60, 3.35, 5.08, 1.52, "How", [
    "Tiny boxes get up to 2.49× weight; large stay 1.00×.",
], fill=TINT_AMBER, accent=AMBER, title_pt=16, body_pt=14)

card(s7, 7.60, 5.15, 5.08, 1.55, "Effect", [
    "+10.1% more gradient focus on small objects.",
], fill=TINT_GREEN, accent=EMERALD, title_pt=16, body_pt=14)

notes(s7, "In dfine_criterion.py, we compute an exponential weight from box area and multiply both the localization loss and distillation loss by it. Tiny objects get up to 2.49x stronger gradients.")


# =============================================================================
# SLIDE 8: EXTENSION 1 — BEFORE & AFTER RESULTS
# =============================================================================
s8 = prs.slides.add_slide(BLANK)
header(s8, "Extension 1  •  Results", "Scale-Aware Loss: Before vs. After Results", 8)

img(s8, "fig_before_after_ext1_weights.png", 0.60, 1.35, 7.35, 3.45)
img(s8, "fig_ext1_results.png", 8.05, 1.35, 4.68, 3.45)

tbl(
    s8, 0.65, 4.98, 12.03, 1.92,
    ["Metric (Common Objects in Context)", "Before (Original)", "After (Extension 1)", "Gain"],
    [
        ["Small-Object Training Focus (3,816 boxes)", f"{wa['small']['share_vanilla']}%", f"{wa['small']['share_ext1']}%", "+10.1%"],
        ["Overall / 50% Average Precision (60-step test)", f"{vm['AP']} / {vm['AP50']}", f"{em['AP']} / {em['AP50']}", "+0.11 / +0.21"],
        ["Small / Medium Average Precision (60-step test)", f"{vm['AP_small']} / {vm['AP_medium']}", f"{em['AP_small']} / {em['AP_medium']}", "+0.10 / +0.35"],
    ],
    hi=[0, 1, 2], pt=12.0,
)

notes(s8, "Left: real scene showing 1.00x uniform weights before vs. 2.49x tiny-object weights after. Right and bottom: +10.1% small-object gradient shift and gains across overall, small, and medium Average Precision.")


# =============================================================================
# SLIDE 9: EXTENSION 2 — CODE
# =============================================================================
s9 = prs.slides.add_slide(BLANK)
header(s9, "Extension 2  •  Code", "Early Exit Using Uncertainty: Where and How", 9)

code_box(s9, 0.65, 1.55, 6.65, 5.15, "src/zoo/dfine/dfine_decoder.py", [
    "# Inside TransformerDecoder.forward() at Layers 1 & 2:",
    "elif entropy_threshold > 0:",
    "    prob = F.softmax(pred_corners.reshape(B, Q, 4, 33), dim=-1)",
    "    entropy = -(prob * (prob + 1e-8).log()).sum(-1).mean(-1)",
    "    high_conf = scores.sigmoid().max(-1)[0] > 0.3",
    "    if high_conf.any() and entropy[high_conf].mean() < entropy_threshold:",
    "        break   # Sharp already -> skip remaining layers!",
], pt=11.0)

card(s9, 7.60, 1.55, 5.08, 1.52, "Where", [
    "TransformerDecoder (dfine_decoder.py, ~30 lines).",
], fill=SURFACE, accent=CRIMSON, title_pt=16, body_pt=14)

card(s9, 7.60, 3.35, 5.08, 1.52, "How", [
    "Exits early when edge Shannon Entropy is low (no retraining).",
], fill=TINT_RED, accent=CRIMSON, title_pt=16, body_pt=14)

card(s9, 7.60, 5.15, 5.08, 1.55, "Effect", [
    "Up to 1.87× faster decoder (58.4 → 31.2 milliseconds).",
], fill=TINT_GREEN, accent=EMERALD, title_pt=16, body_pt=14)

notes(s9, "In dfine_decoder.py, we compute Shannon Entropy at Layer 1 and Layer 2. When confident boxes already have sharp distributions, we exit early with zero retraining.")


# =============================================================================
# SLIDE 10: EXTENSION 2 — BEFORE & AFTER RESULTS
# =============================================================================
s10 = prs.slides.add_slide(BLANK)
header(s10, "Extension 2  •  Results", "Early Exit: Before vs. After Visual and Speedup", 10)

img(s10, "fig_before_after_ext2_early_exit.png", 0.60, 1.35, 6.50, 5.50)
img(s10, "fig_ext2_pareto.png", 7.20, 1.35, 5.53, 2.85)

tbl(
    s10, 7.22, 4.35, 5.48, 2.48,
    ["Threshold", "Layers", "Decoder", "Speedup", "Accuracy"],
    [
        ["Original (Off)", "3.00", "58.4 ms", "1.00×", f"{b['AP']:.2f}"],
        ["Mild (1.48)", "2.74", "64.3 ms", "0.91×", f"{e2[0]['AP']:.2f} (+0.03)"],
        ["Balanced (1.87)", "2.40", "55.1 ms", "1.06×", f"{e2[1]['AP']:.2f}"],
        ["Fast (2.53)", "1.46", "36.1 ms", "1.62×", f"{e2[3]['AP']:.2f}"],
        ["Very Fast (2.74)", "1.18", "31.2 ms", "1.87×", f"{e2[4]['AP']:.2f}"],
    ],
    hi=[2, 3, 4], pt=10.8,
)

notes(s10, "Left: the easy laptop scene exits at Layer 1 (31 milliseconds vs 60.5), while the dense harbor automatically runs all 3 layers. Right: 500-image Pareto curve reaching 1.87x speedup.")


# =============================================================================
# SLIDE 11: EXTENSION 3 — CODE
# =============================================================================
s11 = prs.slides.add_slide(BLANK)
header(s11, "Extension 3  •  Code", "Confidence Calibration: Where and How", 11)

code_box(s11, 0.65, 1.55, 6.65, 5.15, "src/zoo/dfine/postprocessor.py", [
    "# Inside DFINEPostProcessor.forward():",
    "if self.loc_calibration_gamma < 1.0 and 'pred_corners' in outputs:",
    "    prob = F.softmax(pred_corners.reshape(B, Q, 4, 33), dim=-1)",
    "    s_loc = prob.max(dim=-1)[0].mean(dim=-1, keepdim=True)",
    "",
    "# Blend class score with edge sharpness before ranking:",
    "scores = (scores ** gamma) * (s_loc ** (1.0 - gamma))",
], pt=11.0)

card(s11, 7.60, 1.55, 5.08, 1.52, "Where", [
    "DFINEPostProcessor (postprocessor.py, ~25 lines).",
], fill=SURFACE, accent=EMERALD, title_pt=16, body_pt=14)

card(s11, 7.60, 3.35, 5.08, 1.52, "How", [
    "Blends class score with average edge peak height (no retraining).",
], fill=TINT_GREEN, accent=EMERALD, title_pt=16, body_pt=14)

card(s11, 7.60, 5.15, 5.08, 1.55, "Effect", [
    "+0.4 small, +0.7 medium, +0.4 large Average Precision.",
], fill=TINT_BLUE, accent=COBALT, title_pt=16, body_pt=14)

notes(s11, "In postprocessor.py, we compute edge sharpness s_loc from the final histograms and blend it with the class score. Sharp boxes stay high; flat blurry boxes drop.")


# =============================================================================
# SLIDE 12: EXTENSION 3 — BEFORE & AFTER RESULTS
# =============================================================================
s12 = prs.slides.add_slide(BLANK)
header(s12, "Extension 3  •  Results", "Confidence Calibration: Before vs. After Results", 12)

img(s12, "fig_before_after_ext3_calibration.png", 0.60, 1.35, 6.50, 5.50)
img(s12, "fig_ext3_ablation.png", 7.20, 1.35, 5.53, 2.85)

tbl(
    s12, 7.22, 4.35, 5.48, 2.48,
    ["Gamma", "Small", "Medium", "Large", "Overall"],
    [
        ["Before: 1.0", f"{b['AP_small']:.1f}", f"{b['AP_medium']:.1f}", f"{b['AP_large']:.1f}", f"{b['AP']:.1f}"],
        ["After: 0.9", f"{e3['0.9']['AP_small']:.1f}", f"{e3['0.9']['AP_medium']:.1f} (+0.4)", f"{e3['0.9']['AP_large']:.1f} (+0.2)", f"{e3['0.9']['AP']:.1f}"],
        ["After: 0.8", f"{e3['0.8']['AP_small']:.1f}", f"{e3['0.8']['AP_medium']:.1f} (+0.7)", f"{e3['0.8']['AP_large']:.1f} (+0.4)", f"{e3['0.8']['AP']:.1f}"],
        ["After: 0.7", f"{e3['0.7']['AP_small']:.1f} (+0.4)", f"{e3['0.7']['AP_medium']:.1f} (+0.7)", f"{e3['0.7']['AP_large']:.1f} (+0.2)", f"{e3['0.7']['AP']:.1f}"],
        ["After: 0.5", f"{e3['0.5']['AP_small']:.1f}", f"{e3['0.5']['AP_medium']:.1f}", f"{e3['0.5']['AP_large']:.1f}", f"{e3['0.5']['AP']:.1f}"],
    ],
    hi=[2, 3], pt=10.8,
)

notes(s12, "Left: real edge histograms — sharp green peak stays high (0.78), flat red histogram drops below threshold (0.44). Right: gamma 0.7 to 0.8 improves small, medium, and large Average Precision.")


# =============================================================================
# SLIDE 13: CONCLUSION & QUESTIONS
# =============================================================================
s13 = prs.slides.add_slide(BLANK)
header(s13, "Conclusion", "Summary of Results and Takeaways", 13)

kpi(s13, 0.65, 1.48, 3.78, 1.65, "+10.1%", "Small-Object Gradient Focus\n(Extension 1: dfine_criterion.py)", accent=AMBER, fill=TINT_AMBER)
kpi(s13, 4.78, 1.48, 3.78, 1.65, "1.87× Faster", "Decoder Speedup (Zero Retraining)\n(Extension 2: dfine_decoder.py)", accent=CRIMSON, fill=TINT_RED)
kpi(s13, 8.90, 1.48, 3.78, 1.65, "+0.4 / +0.7", "Small & Medium Accuracy Gain\n(Extension 3: postprocessor.py)", accent=EMERALD, fill=TINT_GREEN)

# Clean dark closing card
qa = s13.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(3.55), Inches(12.03), Inches(3.25))
qa.adjustments[0] = 0.06
qa.fill.solid(); qa.fill.fore_color.rgb = MIDNIGHT; qa.line.fill.background()
qtf = qa.text_frame; qtf.word_wrap = True; qtf.vertical_anchor = MSO_ANCHOR.MIDDLE
p1 = qtf.paragraphs[0]
p1.text = "Thank You!   Any Questions?"
p1.alignment = PP_ALIGN.CENTER
p1.font.name = "Calibri"; p1.font.size = Pt(36); p1.font.bold = True; p1.font.color.rgb = WHITE
p1.space_after = Pt(14)
p2 = qtf.add_paragraph()
p2.text = "Group Members:   bscs23177   •   bscs23136   •   bscs23183"
p2.alignment = PP_ALIGN.CENTER
p2.font.name = "Calibri"; p2.font.size = Pt(17); p2.font.bold = True; p2.font.color.rgb = SKY
p2.space_after = Pt(8)
p3 = qtf.add_paragraph()
p3.text = "3 files modified  •  Under 80 lines of PyTorch  •  500 real test images (3,816 objects)"
p3.alignment = PP_ALIGN.CENTER
p3.font.name = "Calibri"; p3.font.size = Pt(13.5); p3.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

notes(s13, "In summary: three modular extensions in under 80 lines of code — stronger small-object training, up to 1.87x faster decoder, and sharper confidence calibration. Thank you! We are happy to answer any questions.")

try:
    prs.save(OUT_PPTX)
    print("Saved:", OUT_PPTX, "Slides:", len(prs.slides))
except PermissionError:
    alt = OUT_PPTX.replace(".pptx", "_Final.pptx")
    prs.save(alt)
    print("Saved (original locked in PowerPoint):", alt, "Slides:", len(prs.slides))
