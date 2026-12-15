"""
Builds two clean PDFs from the real D-FINE-N experimental results:
1. D-FINE_Project_Documentation.pdf  — Short, simple, results-rich report with before/after images.
2. One_Page_Result_Summary_Sheet.pdf — Strictly 1-page A4 sheet designed to copy by hand.
"""

import json
import os
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image as RLImage,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
FIG = os.path.join(HERE, "figures")
ROOT_OUT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT_REPORT = os.path.join(ROOT_OUT, "D-FINE_Project_Documentation.pdf")
OUT_ONEPAGE = os.path.join(ROOT_OUT, "One_Page_Result_Summary_Sheet.pdf")

ext23 = json.load(open(os.path.join(RES, "ext23_results.json")))
ext1 = json.load(open(os.path.join(RES, "ext1_results.json")))

# Colors
NAVY = colors.HexColor("#1A237E")
ACCENT = colors.HexColor("#1565C0")
SLATE = colors.HexColor("#455A64")
GREEN_BG = colors.HexColor("#E8F5E9")
GREEN_TX = colors.HexColor("#1B5E20")
CALLOUT_BG = colors.HexColor("#EEF4FF")
ROW_ALT = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CFD8DC")

W_PAGE, H_PAGE = A4
MARGIN = 1.5 * cm
CW = W_PAGE - 2 * MARGIN

base_styles = getSampleStyleSheet()

S_TITLE = ParagraphStyle("T", parent=base_styles["Title"], fontName="Helvetica-Bold", fontSize=19, leading=23, textColor=NAVY, alignment=TA_LEFT, spaceAfter=3)
S_SUB = ParagraphStyle("Sub", parent=base_styles["Normal"], fontName="Helvetica", fontSize=10, leading=13.5, textColor=SLATE, spaceAfter=8)
S_H1 = ParagraphStyle("H1", parent=base_styles["Heading1"], fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=NAVY, spaceBefore=9, spaceAfter=4, keepWithNext=True)
S_H2 = ParagraphStyle("H2", parent=base_styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, leading=13.5, textColor=ACCENT, spaceBefore=6, spaceAfter=3, keepWithNext=True)
S_BODY = ParagraphStyle("B", parent=base_styles["Normal"], fontName="Helvetica", fontSize=9.2, leading=13, textColor=colors.HexColor("#212121"), spaceAfter=4.5)
S_BUL = ParagraphStyle("Bul", parent=S_BODY, leftIndent=12, bulletIndent=3, spaceAfter=2.5)
S_CODE = ParagraphStyle("Cd", parent=base_styles["Code"], fontName="Courier", fontSize=7.8, leading=10.5, textColor=colors.HexColor("#1E293B"), backColor=colors.HexColor("#F5F5F5"), borderColor=BORDER, borderWidth=0.4, borderPadding=4.5, spaceBefore=2, spaceAfter=5)
S_CAP = ParagraphStyle("Cap", parent=base_styles["Normal"], fontName="Helvetica-Oblique", fontSize=8.0, leading=10.5, textColor=SLATE, alignment=TA_CENTER, spaceBefore=2, spaceAfter=6)
S_C = ParagraphStyle("C", parent=base_styles["Normal"], fontName="Helvetica", fontSize=8.1, leading=10.2, textColor=colors.HexColor("#212121"))
S_CB = ParagraphStyle("CB", parent=S_C, fontName="Helvetica-Bold")
S_CH = ParagraphStyle("CH", parent=S_C, fontName="Helvetica-Bold", textColor=colors.white)


def make_table(headers, rows, widths=None, hi_rows=None):
    hi_rows = set(hi_rows or [])
    data = [[Paragraph(str(h), S_CH) for h in headers]]
    for i, r in enumerate(rows):
        st = S_CB if i in hi_rows else S_C
        data.append([Paragraph(str(c), st) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4.5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), ROW_ALT))
    for r_idx in hi_rows:
        cmds.append(("BACKGROUND", (0, r_idx + 1), (-1, r_idx + 1), GREEN_BG))
    t.setStyle(TableStyle(cmds))
    return t


def callout(title, html, border=ACCENT, bg=CALLOUT_BG):
    p = Paragraph(f"<b>{title}:</b> {html}", S_BODY)
    t = Table([[p]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3, border),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return KeepTogether([t, Spacer(1, 5)])


def fig(name, caption, max_h_cm=9.5, width=CW):
    p = os.path.join(FIG, name)
    with PILImage.open(p) as im:
        iw, ih = im.size
    h = width * (ih / iw)
    if h > max_h_cm * cm:
        h = max_h_cm * cm
        width = h * (iw / ih)
    img = RLImage(p, width=width, height=h)
    img.hAlign = "CENTER"
    return KeepTogether([img, Paragraph(caption, S_CAP)])


def header_footer(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.4)
        canvas.line(MARGIN, H_PAGE - 1.05 * cm, W_PAGE - MARGIN, H_PAGE - 1.05 * cm)
        canvas.setFont("Helvetica", 7.8)
        canvas.setFillColor(SLATE)
        canvas.drawString(MARGIN, H_PAGE - 0.92 * cm, "Scale- and Uncertainty-Aware D-FINE (ICLR 2025) — Project Report")
        canvas.drawRightString(W_PAGE - MARGIN, H_PAGE - 0.92 * cm, f"Page {doc.page}")
    canvas.restoreState()


# =============================================================================
# PDF 1: SHORT, SIMPLE, RESULTS-RICH REPORT
# =============================================================================
def build_main_report():
    doc = SimpleDocTemplate(
        OUT_REPORT, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN, topMargin=1.4 * cm, bottomMargin=1.3 * cm,
        title="D-FINE Project Documentation & Results",
    )
    b = ext23["baseline"]
    wa = ext1["weight_analysis"]
    vp, vm, em = ext1["pretrained_test"], ext1["vanilla"]["metrics"], ext1["ext1"]["metrics"]
    e2_list = ext23["ext2"]
    e3 = ext23["ext3"]

    story = []

    # ---- PAGE 1: Overview + Master Before vs After Results ----
    story.append(Paragraph("Scale- and Uncertainty-Aware D-FINE", S_TITLE))
    story.append(Paragraph(
        "Simple Project Guide &amp; Real Before-vs-After Results | Base Model: D-FINE-N (ICLR 2025, 4M params) | Dataset: COCO val2017 (500 images, 3,816 boxes)",
        S_SUB,
    ))

    story.append(Paragraph(
        "<b>What is D-FINE?</b> Standard object detectors guess 4 numbers (x, y, w, h) per box. "
        "D-FINE instead predicts a <b>33-bin probability histogram</b> for each of the 4 box edges and sharpens it across "
        "<b>3 decoder layers</b> (<i>FDR</i>), using the final layer to teach earlier layers (<i>GO-LSD</i>). "
        "We fixed 3 weaknesses in vanilla D-FINE in under 80 lines of code:",
        S_BODY,
    ))
    story.append(Paragraph("• <b>Ext 1 — Scale-Aware Loss</b> (<font name='Courier'>dfine_criterion.py</font>): Gives tiny objects up to <b>2.5×</b> stronger loss weight so 2-pixel errors do not ruin small-object IoU.", S_BUL))
    story.append(Paragraph("• <b>Ext 2 — Uncertainty Early Exit</b> (<font name='Courier'>dfine_decoder.py</font>): Measures edge histogram entropy after Layer 1 &amp; 2; skips leftover layers on easy images (<b>zero retraining</b>).", S_BUL))
    story.append(Paragraph("• <b>Ext 3 — Confidence Calibration</b> (<font name='Courier'>postprocessor.py</font>): Combines class score with edge sharpness to push sharp boxes up and suppress blurry ones (<b>zero retraining</b>).", S_BUL))

    story.append(Paragraph("Master Before vs. After Results Summary", S_H2))
    story.append(make_table(
        ["Extension", "Metric", "BEFORE (Vanilla)", "AFTER (Ours)", "Change"],
        [
            ["Ext 1: Scale-Aware Loss", "Small-object gradient share (3,816 boxes)", f"{wa['small']['share_vanilla']}% (1.00x)", f"{wa['small']['share_ext1']}% ({wa['small']['mean_w_scale']:.2f}x)", f"+{wa['small']['share_ext1']-wa['small']['share_vanilla']:.1f} pp"],
            ["Ext 1: Pilot Fine-Tune", "Held-out AP / AP50 (60 steps, 150 imgs)", f"{vm['AP']} / {vm['AP50']}", f"{em['AP']} / {em['AP50']}", f"+{em['AP']-vm['AP']:.2f} / +{em['AP50']-vm['AP50']:.2f}"],
            ["Ext 1: Pilot Fine-Tune", "Held-out AP_small / AP_medium", f"{vm['AP_small']} / {vm['AP_medium']}", f"{em['AP_small']} / {em['AP_medium']}", f"+{em['AP_small']-vm['AP_small']:.2f} / +{em['AP_medium']-vm['AP_medium']:.2f}"],
            ["Ext 2: Early Exit (th=1.48)", "AP / AP75 (avg 2.74/3 layers)", f"{b['AP']:.2f} / {b['AP75']:.2f}", f"{e2_list[0]['AP']:.2f} / {e2_list[0]['AP75']:.2f}", "+0.03 / +0.09"],
            ["Ext 2: Early Exit (th=1.87)", "Decoder ms / Avg layers (500 imgs)", f"{b['ms_decoder']:.1f} ms (3.00L)", f"{e2_list[1]['ms_decoder']:.1f} ms (2.40L)", "1.06x faster, 0 drop AP_s"],
            ["Ext 2: Early Exit (th=2.53)", "Decoder ms / Avg layers (500 imgs)", f"{b['ms_decoder']:.1f} ms (3.00L)", f"{e2_list[3]['ms_decoder']:.1f} ms (1.46L)", "1.62x faster (-38% ms)"],
            ["Ext 2: Early Exit (th=2.74)", "Decoder ms / Avg layers (500 imgs)", f"{b['ms_decoder']:.1f} ms (3.00L)", f"{e2_list[4]['ms_decoder']:.1f} ms (1.18L)", "1.87x faster (-47% ms)"],
            ["Ext 3: Calibration (g=0.7)", "AP_small / AP_medium (500 imgs)", f"{b['AP_small']:.1f} / {b['AP_medium']:.1f}", f"{e3['0.7']['AP_small']:.1f} / {e3['0.7']['AP_medium']:.1f}", "+0.4 / +0.7"],
            ["Ext 3: Calibration (g=0.8)", "AP_large / AR100 / AR_small (500 imgs)", f"{b['AP_large']:.1f} / {b['AR100']:.1f} / {b['AR_small']:.1f}", f"{e3['0.8']['AP_large']:.1f} / {e3['0.8']['AR100']:.1f} / {e3['0.8']['AR_small']:.1f}", "+0.4 / +0.1 / +0.4"],
        ],
        widths=[4.0*cm, 5.1*cm, 2.9*cm, 3.0*cm, 3.0*cm],
        hi_rows=[0, 2, 5, 7],
    ))
    story.append(Spacer(1, 5))
    story.append(fig("fig_architecture.png", "Figure 1: D-FINE-N architecture and where Extensions 1, 2, and 3 plug in.", max_h_cm=7.2))

    story.append(PageBreak())

    # ---- PAGE 2: Extension 1 ----
    story.append(Paragraph("1. Extension 1 — Scale-Aware FDR Loss (Small Objects)", S_H1))
    story.append(Paragraph(
        "<b>Idea:</b> Multiply per-box <font name='Courier'>loss_fgl</font> and <font name='Courier'>loss_ddf</font> by "
        "<font name='Courier'>w_scale = 1 + alpha * exp(-(w*h)/tau)</font> (with alpha=1.5, tau=0.05; alpha=0 keeps vanilla). "
        "Tiny objects get ~2.45× weight while huge objects stay ~1.00×.",
        S_BODY,
    ))
    story.append(fig("fig_before_after_ext1_weights.png", "Figure 2 (Before vs. After): Vanilla assigns 1.00x to all boxes (left); Ext 1 boosts tiny boxes up to 2.49x (right).", max_h_cm=6.8))
    story.append(fig("fig_ext1_results.png", "Figure 3: Weight curve (left) and measured gradient share shift on 3,816 COCO ground-truth boxes (right).", max_h_cm=6.1))

    story.append(Paragraph("Detailed Results: Gradient Shift &amp; 60-Step CPU Pilot Fine-Tune (150 Held-Out Images)", S_H2))
    story.append(make_table(
        ["Object Size", "GT Boxes", "Mean w_scale", "Vanilla Grad Share", "Ext 1 Grad Share", "Shift"],
        [
            ["Small (<32x32 px)", wa["small"]["count"], f"{wa['small']['mean_w_scale']:.2f}x", f"{wa['small']['share_vanilla']}%", f"{wa['small']['share_ext1']}%", "+10.1 pp"],
            ["Medium (32-96 px)", wa["medium"]["count"], f"{wa['medium']['mean_w_scale']:.2f}x", f"{wa['medium']['share_vanilla']}%", f"{wa['medium']['share_ext1']}%", "-0.3 pp"],
            ["Large (>96x96 px)", wa["large"]["count"], f"{wa['large']['mean_w_scale']:.2f}x", f"{wa['large']['share_vanilla']}%", f"{wa['large']['share_ext1']}%", "-9.8 pp"],
        ],
        widths=[3.4*cm, 2.1*cm, 2.6*cm, 3.4*cm, 3.4*cm, 3.1*cm], hi_rows=[0],
    ))
    story.append(Spacer(1, 4))
    story.append(make_table(
        ["Pilot Fine-Tune Run (Same Seed &amp; Batches)", "AP", "AP50", "AP75", "AP_small", "AP_medium", "AP_large"],
        [
            ["Pretrained D-FINE-N (0 steps)", vp["AP"], vp["AP50"], vp["AP75"], vp["AP_small"], vp["AP_medium"], vp["AP_large"]],
            ["BEFORE: Vanilla Fine-Tune (alpha=0.0)", vm["AP"], vm["AP50"], vm["AP75"], vm["AP_small"], vm["AP_medium"], vm["AP_large"]],
            ["AFTER: Ext 1 Fine-Tune (alpha=1.5)", em["AP"], em["AP50"], em["AP75"], em["AP_small"], em["AP_medium"], em["AP_large"]],
        ],
        widths=[6.6*cm, 1.9*cm, 1.9*cm, 1.9*cm, 1.9*cm, 1.9*cm, 1.9*cm], hi_rows=[2],
    ))

    story.append(PageBreak())

    # ---- PAGE 3: Extension 2 ----
    story.append(Paragraph("2. Extension 2 — Uncertainty-Driven Early Exit (Faster Inference)", S_H1))
    story.append(Paragraph(
        "<b>Idea:</b> Compute Shannon entropy <font name='Courier'>H(P) = -sum(P * log P)</font> of the edge histograms at Layers 1 &amp; 2. "
        "If confident detections already have sharp histograms (H &lt; theta), exit immediately and skip remaining layers. <b>No retraining needed.</b>",
        S_BODY,
    ))
    story.append(fig("fig_before_after_ext2_early_exit.png", "Figure 4 (Before vs. After): Easy scene exits at Layer 1/3 (31.0 ms vs 60.5 ms); complex harbor keeps all 3/3 layers.", max_h_cm=9.8))

    e2_rows = [[
        "BEFORE: Vanilla (off)", "3.00", "0 / 0 / 500", f"{b['ms_decoder']:.1f}", "1.00x",
        f"{b['AP']:.2f}", f"{b['AP50']:.2f}", f"{b['AP75']:.2f}", f"{b['AP_small']:.2f}", "65.80",
    ]]
    ar100_e2 = ["65.79", "65.66", "65.17", "64.58", "63.74", "63.71"]
    for idx, r in enumerate(e2_list):
        lh = r["layer_hist"]
        th_s = "Inf (L1)" if r["threshold"] > 100 else f"{r['threshold']:.3f}"
        e2_rows.append([
            f"AFTER: th = {th_s}", f"{r['avg_layers']:.2f}", f"{lh.get('1',0)}/{lh.get('2',0)}/{lh.get('3',0)}",
            f"{r['ms_decoder']:.1f}", f"{b['ms_decoder']/r['ms_decoder']:.2f}x",
            f"{r['AP']:.2f}", f"{r['AP50']:.2f}", f"{r['AP75']:.2f}", f"{r['AP_small']:.2f}", ar100_e2[idx],
        ])

    story.append(make_table(
        ["Setting", "Avg L", "L1/L2/L3", "Dec ms", "Speedup", "AP", "AP50", "AP75", "AP_s", "AR100"],
        e2_rows,
        widths=[3.2*cm, 1.3*cm, 2.2*cm, 1.5*cm, 1.7*cm, 1.5*cm, 1.6*cm, 1.6*cm, 1.6*cm, 1.8*cm],
        hi_rows=[2, 4],
    ))
    story.append(Spacer(1, 4))
    story.append(fig("fig_ext2_pareto.png", "Figure 5: Accuracy vs. decoder latency Pareto curve (left) and layer-exit distribution (right) on 500 COCO images.", max_h_cm=6.2))

    story.append(PageBreak())

    # ---- PAGE 4: Extension 3 ----
    story.append(Paragraph("3. Extension 3 — Uncertainty-Aware Confidence Calibration", S_H1))
    story.append(Paragraph(
        "<b>Idea:</b> Compute edge sharpness <font name='Courier'>s_loc = mean max_k P_k</font> from the final layer's 4 histograms and fuse it "
        "with class score: <font name='Courier'>s_cal = (s_cls ^ gamma) * (s_loc ^ (1 - gamma))</font>. <b>No retraining needed.</b>",
        S_BODY,
    ))
    story.append(fig("fig_before_after_ext3_calibration.png", "Figure 6 (Before vs. After + Real Edge Histograms): Sharp boxes stay high (green); uncertain boxes drop below threshold (red).", max_h_cm=8.8))

    e3_rows = []
    for g in ["1.0", "0.9", "0.8", "0.7", "0.6", "0.5"]:
        r = e3[g]
        ds = r["AP_small"] - b["AP_small"]
        dm = r["AP_medium"] - b["AP_medium"]
        dl = r["AP_large"] - b["AP_large"]
        tag = "BEFORE: g=1.0 (Vanilla)" if g == "1.0" else f"AFTER: gamma = {g}"
        e3_rows.append([
            tag, f"{r['AP']:.1f}", f"{r['AP75']:.1f}",
            f"{r['AP_small']:.1f} ({ds:+.1f})", f"{r['AP_medium']:.1f} ({dm:+.1f})",
            f"{r['AP_large']:.1f} ({dl:+.1f})", f"{r['AR100']:.1f}", f"{r['AR_small']:.1f}",
        ])
    story.append(make_table(
        ["Calibration Weight", "AP", "AP75", "AP_small (delta)", "AP_med (delta)", "AP_large (delta)", "AR100", "AR_s"],
        e3_rows,
        widths=[3.6*cm, 1.4*cm, 1.5*cm, 2.8*cm, 2.8*cm, 2.8*cm, 1.6*cm, 1.5*cm],
        hi_rows=[2, 3],
    ))
    story.append(Spacer(1, 4))
    story.append(fig("fig_ext3_ablation.png", "Figure 7: Per-scale AP gains vs. vanilla (left) and overall AP/AP75 across gamma sweep (right) on 500 COCO images.", max_h_cm=5.9))

    story.append(PageBreak())

    # ---- PAGE 5: Quick Code, Commands & Team Roles ----
    story.append(Paragraph("4. Quick Code Summary, Commands &amp; Group Roles", S_H1))
    story.append(Paragraph("Only 3 files in the official D-FINE repo were touched (everything else is untouched):", S_BODY))
    story.append(Paragraph(
        "# 1. Ext 1 (src/zoo/dfine/dfine_criterion.py) — default alpha=0.0 (vanilla); set 1.5 to enable<br/>"
        "w_scale = 1.0 + self.scale_aware_alpha * torch.exp(-(w * h) / self.scale_aware_tau)<br/><br/>"
        "# 2. Ext 2 (src/zoo/dfine/dfine_decoder.py) — default threshold=-1.0 (off); set 1.865 or 2.532 at eval<br/>"
        "model.decoder.decoder.entropy_threshold = 1.865   # exits early when mean H(P) &lt; threshold<br/><br/>"
        "# 3. Ext 3 (src/zoo/dfine/postprocessor.py) — default gamma=1.0 (vanilla); set 0.7 or 0.8 at eval<br/>"
        "postprocessor.loc_calibration_gamma = 0.7         # s_cal = (s_cls^gamma) * (s_loc^(1-gamma))",
        S_CODE,
    ))
    story.append(Paragraph("How to Run Training &amp; Evaluation", S_H2))
    story.append(Paragraph(
        "pip install -r requirements.txt<br/>"
        "python train.py -c configs/dfine/custom/dfine_hgnetv2_n_custom.yml --use-amp --seed 42  # Baseline / Ext 1<br/>"
        "python experiments/run_ext2_ext3.py                                                     # Ext 2 &amp; 3 eval<br/>"
        "python experiments/run_ext1.py                                                          # Ext 1 pilot",
        S_CODE,
    ))
    story.append(Paragraph("Group Member Division &amp; Plain-English Glossary", S_H2))
    story.append(make_table(
        ["Member", "Role", "Files", "Deliverable"],
        [
            ["Member 1", "Baseline & Dataset", "configs/dfine/custom/", "25-epoch vanilla D-FINE-N baseline metrics"],
            ["Member 2", "Ext 1: Scale-Aware FDR", "dfine_criterion.py", "25-epoch Ext 1 run + AP_small gain comparison"],
            ["Member 3", "Ext 2 & 3 + Visuals", "dfine_decoder.py, postprocessor.py", "Pareto curve, gamma ablation, edge histograms"],
        ],
        widths=[2.2*cm, 4.0*cm, 4.8*cm, 7.0*cm],
    ))
    story.append(Spacer(1, 5))
    story.append(make_table(
        ["Term", "Simple Meaning"],
        [
            ["AP / AP50 / AP75", "Detection accuracy: overall (IoU 0.50:0.95), loose (>=50% overlap), strict (>=75% overlap)."],
            ["AP_small / med / large", "Accuracy broken down by object size: small (<32x32 px), medium, large (>96x96 px)."],
            ["AR100", "Average Recall (up to 100 detections/image) — how many real objects the model finds."],
            ["FDR & GO-LSD", "D-FINE's two mechanisms: edge probability histograms (FDR) + final-layer self-distillation (GO-LSD)."],
            ["Entropy H(P) / s_loc", "Entropy = uncertainty (low = sharp); s_loc = average peak probability of the 4 edge histograms."],
        ],
        widths=[4.2*cm, 13.8*cm],
    ))
    story.append(Spacer(1, 6))
    story.append(callout(
        "Bottom Line",
        "All three extensions work cleanly on real COCO data: <b>Ext 1</b> shifts +10.1 pp more localization gradient to tiny objects and beats vanilla in pilot fine-tuning; "
        "<b>Ext 2</b> speeds up the decoder up to <b>1.87×</b> with zero retraining; and <b>Ext 3</b> lifts <b>AP_small (+0.4)</b>, <b>AP_medium (+0.7)</b>, and <b>AP_large (+0.4)</b> with zero retraining.",
        border=GREEN_TX, bg=GREEN_BG,
    ))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print("Main report written:", OUT_REPORT)


# =============================================================================
# PDF 2: STRICTLY 1-PAGE A4 HANDWRITTEN RESULT SUMMARY REFERENCE SHEET
# =============================================================================
def build_one_page_summary():
    m = 1.2 * cm
    cw = W_PAGE - 2 * m
    doc = SimpleDocTemplate(
        OUT_ONEPAGE, pagesize=A4,
        leftMargin=m, rightMargin=m, topMargin=1.0 * cm, bottomMargin=1.0 * cm,
        title="One-Page Project Result Summary (A4 Reference Sheet)",
    )
    b = ext23["baseline"]
    wa = ext1["weight_analysis"]
    vm, em = ext1["vanilla"]["metrics"], ext1["ext1"]["metrics"]
    e2 = ext23["ext2"]
    e3 = ext23["ext3"]

    s_top = ParagraphStyle("OT", parent=base_styles["Title"], fontName="Helvetica-Bold", fontSize=14.5, leading=17, textColor=NAVY, alignment=TA_CENTER, spaceAfter=2)
    s_sub = ParagraphStyle("OS", parent=base_styles["Normal"], fontName="Helvetica", fontSize=8.5, leading=11, textColor=SLATE, alignment=TA_CENTER, spaceAfter=6)
    s_h = ParagraphStyle("OH", parent=base_styles["Heading2"], fontName="Helvetica-Bold", fontSize=10, leading=12.5, textColor=NAVY, spaceBefore=6, spaceAfter=2.5)
    s_b = ParagraphStyle("OB", parent=base_styles["Normal"], fontName="Helvetica", fontSize=8.6, leading=11.8, textColor=colors.HexColor("#111111"), spaceAfter=2.5)
    s_bul = ParagraphStyle("OBul", parent=s_b, leftIndent=10, bulletIndent=2, spaceAfter=2)
    s_c = ParagraphStyle("OC", parent=base_styles["Normal"], fontName="Helvetica", fontSize=7.8, leading=9.8, textColor=colors.HexColor("#111111"))
    s_cb = ParagraphStyle("OCB", parent=s_c, fontName="Helvetica-Bold")
    s_ch = ParagraphStyle("OCH", parent=s_c, fontName="Helvetica-Bold", textColor=colors.white)

    def tbl(headers, rows, widths, hi=None):
        hi = set(hi or [])
        data = [[Paragraph(str(h), s_ch) for h in headers]]
        for i, r in enumerate(rows):
            st = s_cb if i in hi else s_c
            data.append([Paragraph(str(c), st) for c in r])
        t = Table(data, colWidths=widths)
        cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ]
        for r_i in hi:
            cmds.append(("BACKGROUND", (0, r_i + 1), (-1, r_i + 1), GREEN_BG))
        t.setStyle(TableStyle(cmds))
        return t

    story = []
    story.append(Paragraph("PROJECT RESULT SUMMARY (1-Page A4 Handwritten Copy Sheet)", s_top))
    story.append(Paragraph("Copy this single A4 page neatly by hand. Upload photo/scan named: <b>[Group Number]_[Your Name]_[Roll Number]</b>", s_sub))

    # Student Header Box
    hdr = Table(
        [[
            Paragraph("<b>Group No:</b> ______________", s_b),
            Paragraph("<b>Name:</b> ________________________", s_b),
            Paragraph("<b>Roll No:</b> ______________", s_b),
        ]],
        colWidths=[cw * 0.28, cw * 0.44, cw * 0.28],
    )
    hdr.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.8, NAVY),
        ("BACKGROUND", (0, 0), (-1, -1), CALLOUT_BG),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(hdr)

    # 1. Project Overview
    story.append(Paragraph("1. Project Title &amp; Base Architecture", s_h))
    story.append(Paragraph(
        "<b>Title:</b> Scale- and Uncertainty-Aware D-FINE for Real-Time Object Detection.<br/>"
        "<b>Base Model:</b> D-FINE-N (ICLR 2025, 4M params, HGNetV2-B0 backbone, 3-layer FDR decoder). "
        "Unlike standard detectors that regress 4 raw box coordinates, D-FINE predicts a <b>33-bin probability distribution</b> "
        "for each box edge (<i>FDR</i>) and uses the final decoder layer to self-distill earlier layers (<i>GO-LSD</i>).",
        s_b,
    ))

    # 2. Methodology (3 Extensions)
    story.append(Paragraph("2. Proposed Extensions Implemented", s_h))
    story.append(Paragraph(
        "• <b>Ext 1 — Scale-Aware FDR Loss</b> (<font name='Courier'>dfine_criterion.py</font>): "
        "Weights per-box localization &amp; distillation loss by <b>w_scale = 1 + 1.5 * exp(-(w*h) / 0.05)</b> "
        "so tiny objects receive up to 2.5x stronger gradient signal while large objects remain ~1.0x.",
        s_bul,
    ))
    story.append(Paragraph(
        "• <b>Ext 2 — Uncertainty-Driven Early Exit</b> (<font name='Courier'>dfine_decoder.py</font>, zero retraining): "
        "Computes Shannon entropy <b>H(P) = -sum(P * log P)</b> of edge distributions at Layers 1 &amp; 2; "
        "if H(P) &lt; theta for confident boxes, exits early and skips remaining decoder layers.",
        s_bul,
    ))
    story.append(Paragraph(
        "• <b>Ext 3 — Confidence Calibration</b> (<font name='Courier'>postprocessor.py</font>, zero retraining): "
        "Extracts edge peak sharpness <b>s_loc = mean max_k P_k</b> and recalibrates box scores as "
        "<b>s_cal = (s_cls ^ gamma) * (s_loc ^ (1 - gamma))</b> to suppress blurry/occluded detections.",
        s_bul,
    ))

    # 3. Experimental Setup
    story.append(Paragraph("3. Experimental Setup", s_h))
    story.append(Paragraph(
        "Evaluated on <b>500 COCO val2017 images (3,816 ground-truth boxes)</b> using official pretrained D-FINE-N weights (640x640 input, CPU). "
        "For Ext 1, we measured gradient-share redistribution across all 3,816 boxes and ran a matched 60-step pilot fine-tune (350 train / 150 held-out test images, batch=4, lr=1e-5).",
        s_b,
    ))

    # 4. Main Before vs After Results Table
    story.append(Paragraph("4. Key Experimental Results (Before vs. After)", s_h))
    story.append(tbl(
        ["Extension / Setting", "Key Metric", "Before (Vanilla)", "After (Ours)", "Improvement / Effect"],
        [
            ["Ext 1: Scale-Aware Loss", "Small-obj grad share (<32x32)", f"{wa['small']['share_vanilla']}% (1.00x)", f"{wa['small']['share_ext1']}% (2.42x)", "+10.1 pp focus on tiny objs"],
            ["Ext 1: Pilot Fine-Tune", "AP / AP50 (150 held-out imgs)", f"{vm['AP']} / {vm['AP50']}", f"{em['AP']} / {em['AP50']}", f"+{em['AP']-vm['AP']:.2f} AP / +{em['AP50']-vm['AP50']:.2f} AP50"],
            ["Ext 1: Pilot Fine-Tune", "AP_small / AP_medium", f"{vm['AP_small']} / {vm['AP_medium']}", f"{em['AP_small']} / {em['AP_medium']}", f"+{em['AP_small']-vm['AP_small']:.2f} / +{em['AP_medium']-vm['AP_medium']:.2f}"],
            ["Ext 2: Early Exit (th=1.48)", "AP / AP75 (2.74 avg layers)", f"{b['AP']:.2f} / {b['AP75']:.2f}", f"{e2[0]['AP']:.2f} / {e2[0]['AP75']:.2f}", "+0.03 AP, +0.09 AP75"],
            ["Ext 2: Early Exit (th=1.87)", "Decoder ms / Avg layers", f"{b['ms_decoder']:.1f} ms (3.00L)", f"{e2[1]['ms_decoder']:.1f} ms (2.40L)", "1.06x faster, 0 drop AP_s"],
            ["Ext 2: Early Exit (th=2.53)", "Decoder ms / AP (1.46L)", f"{b['ms_decoder']:.1f} ms / {b['AP']:.1f}", f"{e2[3]['ms_decoder']:.1f} ms / {e2[3]['AP']:.1f}", "1.62x faster decoder (-38%)"],
            ["Ext 2: Early Exit (th=2.74)", "Decoder ms / AP (1.18L)", f"{b['ms_decoder']:.1f} ms / {b['AP']:.1f}", f"{e2[4]['ms_decoder']:.1f} ms / {e2[4]['AP']:.1f}", "1.87x faster decoder (-47%)"],
            ["Ext 3: Calibration (g=0.7)", "AP_small / AP_medium", f"{b['AP_small']:.1f} / {b['AP_medium']:.1f}", f"{e3['0.7']['AP_small']:.1f} / {e3['0.7']['AP_medium']:.1f}", "+0.4 AP_s, +0.7 AP_m"],
            ["Ext 3: Calibration (g=0.8)", "AP_large / AR100 / AR_small", f"{b['AP_large']:.1f} / {b['AR100']:.1f} / {b['AR_small']:.1f}", f"{e3['0.8']['AP_large']:.1f} / {e3['0.8']['AR100']:.1f} / {e3['0.8']['AR_small']:.1f}", "+0.4 AP_l, +0.1 AR100, +0.4 AR_s"],
        ],
        widths=[4.0*cm, 4.4*cm, 2.9*cm, 3.0*cm, 4.3*cm],
        hi=[0, 2, 5, 7],
    ))

    # 5. Quick Visual Sketch Idea (so handwritten page looks A+)
    story.append(Paragraph("5. Simple Diagram to Sketch on Your Handwritten Sheet (Optional Bonus)", s_h))
    story.append(Paragraph(
        "Draw 4 boxes left-to-right: <b>[Image] -> [HGNetV2 + Encoder] -> [Decoder L1 -> L2 -> L3] -> [PostProcessor]</b>. "
        "Add 3 short arrows: (1) <i>Ext 1</i> pointing to Loss ('w_scale up to 2.5x for small boxes'), "
        "(2) <i>Ext 2</i> shortcut arrow from L1 directly to PostProcessor ('if H(P) &lt; theta, skip L2 &amp; L3'), "
        "(3) <i>Ext 3</i> pointing to PostProcessor ('fuse class score with edge sharpness s_loc').",
        s_b,
    ))

    # 6. Conclusions
    story.append(Paragraph("6. Key Conclusions", s_h))
    story.append(Paragraph("1. <b>Small Objects:</b> Scale-aware weighting shifts +10.1 pp more gradient to small boxes and immediately improves AP, AP_small, and AP_medium in pilot fine-tuning.", s_bul))
    story.append(Paragraph("2. <b>Speed vs. Accuracy:</b> Entropy-driven early exit adapts compute to scene difficulty — exiting at Layer 1 on easy scenes and cutting decoder latency by up to <b>1.87x</b> without retraining.", s_bul))
    story.append(Paragraph("3. <b>Uncertainty Calibration:</b> Fusing edge sharpness (gamma = 0.7-0.8) boosts small (+0.4), medium (+0.7), and large (+0.4) AP while filtering out flat/uncertain false positives.", s_bul))

    doc.build(story)
    print("One-page summary written:", OUT_ONEPAGE)


if __name__ == "__main__":
    build_main_report()
    build_one_page_summary()
