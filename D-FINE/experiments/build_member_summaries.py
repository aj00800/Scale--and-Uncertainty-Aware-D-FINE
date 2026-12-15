"""
Three simple 1-page A4 result summaries (one per group member), written in plain
language with full forms instead of short forms, easy to copy by hand.
Output folder: d:/Desktop/ANN-PROJECT/One_Page_Summaries/
"""

import os
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(HERE, "..", "..", "One_Page_Summaries"))
os.makedirs(OUT_DIR, exist_ok=True)
for f in os.listdir(OUT_DIR):
    if f.endswith(".pdf"):
        os.remove(os.path.join(OUT_DIR, f))

NAVY = colors.HexColor("#1A237E")
GREY = colors.HexColor("#555555")
BORDER = colors.HexColor("#B0BEC5")
LIGHT = colors.HexColor("#EEF4FF")

W, H = A4
M = 1.6 * cm
CW = W - 2 * M
ss = getSampleStyleSheet()
TITLE = ParagraphStyle("t", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=NAVY, alignment=TA_CENTER, spaceAfter=2)
NOTE = ParagraphStyle("n", parent=ss["Normal"], fontName="Helvetica-Oblique", fontSize=8.5, leading=11, textColor=GREY, alignment=TA_CENTER, spaceAfter=8)
HEAD = ParagraphStyle("h", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=NAVY, spaceBefore=8, spaceAfter=3)
BODY = ParagraphStyle("b", parent=ss["Normal"], fontName="Helvetica", fontSize=9.6, leading=13.6, spaceAfter=3)
POINT = ParagraphStyle("p", parent=BODY, leftIndent=12, spaceAfter=2.5)
CELL = ParagraphStyle("c", parent=BODY, fontSize=8.9, leading=11.5, spaceAfter=0)
CELL_H = ParagraphStyle("ch", parent=CELL, fontName="Helvetica-Bold", textColor=colors.white)

PROJECT = (
    "We improved <b>D-FINE</b> (Detection with Fine-grained Distribution Refinement), a fast object "
    "detection model published at the International Conference on Learning Representations 2025. "
    "Instead of guessing four numbers for a bounding box, D-FINE predicts a <b>probability distribution "
    "(histogram)</b> for each of the four box edges and refines it over three decoder layers. "
    "We added <b>three simple extensions</b> and tested them on <b>500 images (3,816 objects)</b> from "
    "the Common Objects in Context (COCO) dataset."
)

EXTENSIONS = [
    "<b>1. Scale-Aware Loss:</b> gives small objects up to 2.5 times more importance during training, "
    "because a 2-pixel error ruins a small box but barely affects a large one.",
    "<b>2. Early Exit:</b> measures how uncertain (spread out) the edge distributions are after each decoder layer. "
    "If the model is already confident, it stops early and skips the remaining layers. No retraining needed.",
    "<b>3. Confidence Calibration:</b> combines the class confidence score with how sharp the edge distribution is, "
    "so well-located boxes are ranked higher and blurry boxes lower. No retraining needed.",
]

RESULTS = [
    ["Extension", "What we measured", "Before", "After"],
    ["1. Scale-Aware Loss", "Share of training focus on small objects", "41.8%", "51.9%"],
    ["1. Scale-Aware Loss", "Average Precision on small objects (short training test)", "29.3", "29.4"],
    ["1. Scale-Aware Loss", "Average Precision on medium objects (short training test)", "50.9", "51.3"],
    ["2. Early Exit", "Decoder time per image (computer processor)", "58.4 ms", "31.2 ms (1.9 times faster)"],
    ["2. Early Exit", "Average decoder layers used per image", "3.0", "1.2"],
    ["2. Early Exit", "Overall Average Precision (mild setting)", "45.10", "45.13 (no loss)"],
    ["3. Confidence Calibration", "Average Precision on small objects", "26.2", "26.6"],
    ["3. Confidence Calibration", "Average Precision on medium objects", "48.5", "49.2"],
    ["3. Confidence Calibration", "Average Precision on large objects", "68.9", "69.3"],
]

CONCLUSION = [
    "Small objects get more attention during training, giving a small accuracy gain in our short test.",
    "Early Exit makes the decoder up to <b>1.9 times faster</b> on easy images without retraining; "
    "the faster setting costs about 3 points of overall Average Precision, the mild setting costs nothing.",
    "Confidence Calibration improves accuracy for small, medium and large objects, "
    "but lowers overall Average Precision slightly, so a light setting works best.",
]

MEMBERS = [
    ("bscs23177", "Baseline Setup and Evaluation",
     "I set up the original D-FINE model with its pretrained weights, prepared the 500-image test set, "
     "and measured the original results (Average Precision 45.1, decoder time 58.4 milliseconds per image) "
     "so that every extension could be compared fairly."),
    ("bscs23136", "Extension 1: Scale-Aware Loss",
     "I changed the training loss so each object is weighted by its size: "
     "<b>weight = 1 + 1.5 &times; e<super>&minus;(area / 0.05)</super></b>. "
     "Tiny objects get about 2.5 times more weight, large objects stay at 1. "
     "I then compared a short training run with and without this change."),
    ("bscs23183", "Extension 2: Early Exit and Extension 3: Confidence Calibration",
     "I added an uncertainty check (entropy) after each decoder layer so the model stops early when it is "
     "confident, and I combined the class score with the sharpness of the edge distribution to re-rank boxes. "
     "I also made the before-and-after images and charts."),
]


def table(rows):
    data = [[Paragraph(c, CELL_H if i == 0 else CELL) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=[3.9 * cm, 7.4 * cm, 2.1 * cm, CW - 13.4 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def build(roll, role, work):
    path = os.path.join(OUT_DIR, f"GroupNumber_YourName_{roll}.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=M, rightMargin=M,
                            topMargin=1.2 * cm, bottomMargin=1.1 * cm,
                            title=f"Project Result Summary - {roll}")
    hdr = Table([[Paragraph("<b>Group Number:</b> ________", BODY),
                  Paragraph("<b>Name:</b> ____________________", BODY),
                  Paragraph(f"<b>Roll Number:</b> {roll}", BODY)]],
                colWidths=[CW * 0.28, CW * 0.42, CW * 0.30])
    hdr.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, NAVY), ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                             ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    s = [
        Paragraph("Project Result Summary", TITLE),
        Paragraph("Scale-Aware and Uncertainty-Aware D-FINE for Real-Time Object Detection", NOTE),
        hdr,
        Paragraph("1. What the Project Is About", HEAD), Paragraph(PROJECT, BODY),
        Paragraph("2. The Three Extensions", HEAD), *[Paragraph(e, POINT) for e in EXTENSIONS],
        Paragraph(f"3. My Part: {role}", HEAD), Paragraph(work, BODY),
        Paragraph("4. Results (Before = original model, After = with our extension)", HEAD), table(RESULTS),
        Paragraph("<i>Average Precision = how accurate the detected boxes are (higher is better, out of 100).</i>", NOTE),
        Paragraph("5. Conclusion", HEAD), *[Paragraph(f"&bull; {c}", POINT) for c in CONCLUSION],
    ]
    doc.build(s)
    pages = len(re.findall(rb"/Type\s*/Page\b", open(path, "rb").read()))
    print(os.path.basename(path), "pages =", pages)


for m in MEMBERS:
    build(*m)
