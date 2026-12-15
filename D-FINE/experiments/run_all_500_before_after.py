"""
Run Before vs. After evaluation and generate side-by-side Before & After
comparison images for ALL 500 images in the COCO val2017 test dataset.

Saves:
  - d:/Desktop/ANN-PROJECT/Before_After_Results/all_500_images/  (500 JPG pairs)
  - d:/Desktop/ANN-PROJECT/D-FINE/experiments/results/full_500_summary.json
Cleans up all temporary downloaded raw files automatically at the end.
"""

import json
import os
import random
import shutil
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import torch
import torchvision.transforms as T
from PIL import Image, ImageDraw, ImageFont
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

from common import decoder_of, load_model
from src.data.dataset.coco_dataset import mscoco_category2name

torch.set_num_threads(os.cpu_count())
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "_tmp_500")
IMG_DIR = os.path.join(TMP, "images")
RES = os.path.join(HERE, "results")
OUT_ALL = os.path.abspath(os.path.join(HERE, "..", "..", "Before_After_Results", "all_500_images"))
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(RES, exist_ok=True)
os.makedirs(OUT_ALL, exist_ok=True)

N_IMAGES = 500
THETA = 1.865
GAMMA = 0.7

# ---------------------------------------------------------------------------
# 1. Download annotations & exact 500-image subset (seed=0, matches earlier eval)
# ---------------------------------------------------------------------------
ann_zip = os.path.join(TMP, "ann.zip")
ann_json = os.path.join(TMP, "annotations", "instances_val2017.json")
if not os.path.exists(ann_json):
    print("Downloading COCO val2017 annotations...")
    urllib.request.urlretrieve("http://images.cocodataset.org/annotations/annotations_trainval2017.zip", ann_zip)
    with zipfile.ZipFile(ann_zip) as z:
        z.extract("annotations/instances_val2017.json", TMP)
    os.remove(ann_zip)

coco_full = json.load(open(ann_json))
random.seed(0)
imgs = list(coco_full["images"])
random.shuffle(imgs)
sub = imgs[:N_IMAGES]
ids = {im["id"] for im in sub}
subset_path = os.path.join(TMP, "val_subset.json")
json.dump(
    {"images": sub, "annotations": [a for a in coco_full["annotations"] if a["image_id"] in ids], "categories": coco_full["categories"]},
    open(subset_path, "w"),
)

print(f"Downloading all {N_IMAGES} COCO val2017 images...")


def fetch(im):
    p = os.path.join(IMG_DIR, im["file_name"])
    if not os.path.exists(p):
        urllib.request.urlretrieve(im["coco_url"], p)


with ThreadPoolExecutor(16) as ex:
    list(ex.map(fetch, sub))

gt = COCO(subset_path)
img_ids = sorted(gt.getImgIds())

# ---------------------------------------------------------------------------
# 2. Load model & run Before (Vanilla 3/3L, gamma=1.0) + After (Ext2+Ext3)
# ---------------------------------------------------------------------------
model, post = load_model()
dec = decoder_of(model)
tf = T.Compose([T.Resize((640, 640)), T.ToTensor()])

_t = {}
model.decoder.register_forward_pre_hook(lambda m, i: _t.__setitem__("s", time.perf_counter()))
model.decoder.register_forward_hook(lambda m, i, o: _t.__setitem__("d", time.perf_counter() - _t["s"]))

try:
    FONT = ImageFont.truetype("arial.ttf", 13)
    FONT_HDR = ImageFont.truetype("arialbd.ttf", 15)
except Exception:
    FONT = ImageFont.load_default()
    FONT_HDR = FONT


def draw_panel(im_pil, res, title, box_color, score_th=0.45):
    W, H = im_pil.size
    hdr_h = 30
    canvas = Image.new("RGB", (W, H + hdr_h), (15, 23, 42))
    canvas.paste(im_pil, (0, hdr_h))
    d = ImageDraw.Draw(canvas)
    d.text((8, 7), title, fill=(255, 255, 255), font=FONT_HDR)

    scores = res["scores"].tolist()
    boxes = res["boxes"].tolist()
    labels = res["labels"].tolist()
    placed = []
    for sc, bx, lb in zip(scores, boxes, labels):
        if sc < score_th:
            continue
        x1, y1, x2, y2 = bx
        y1p, y2p = y1 + hdr_h, y2 + hdr_h
        d.rectangle([x1, y1p, x2, y2p], outline=box_color, width=2)
        txt = f"{mscoco_category2name.get(int(lb), '?')} {sc:.2f}"
        tw = len(txt) * 7 + 8
        th = 16
        tx = max(2, min(x1, W - tw - 2))
        ty = y1p - th if y1p - th >= hdr_h else y1p + 2
        # simple collision nudge
        for _ in range(4):
            if any(not (tx + tw < r[0] or tx > r[2] or ty + th < r[1] or ty > r[3]) for r in placed):
                ty = min(H + hdr_h - th - 2, ty + th + 2)
            else:
                break
        placed.append((tx, ty, tx + tw, ty + th))
        d.rectangle([tx, ty, tx + tw, ty + th], fill=box_color)
        d.text((tx + 3, ty + 1), txt, fill=(255, 255, 255), font=FONT)
    return canvas


def to_coco_dets(iid, res):
    out = []
    for lb, bx, sc in zip(res["labels"].tolist(), res["boxes"].tolist(), res["scores"].tolist()):
        x1, y1, x2, y2 = bx
        out.append(dict(image_id=iid, category_id=int(lb), bbox=[x1, y1, x2 - x1, y2 - y1], score=sc))
    return out


dets_before, dets_after = [], []
ms_b_list, ms_a_list, layers_a = [], [], []
t0 = time.time()

with torch.no_grad():
    for _ in range(3):
        model(torch.rand(1, 3, 640, 640))

    for idx, iid in enumerate(img_ids):
        info = gt.loadImgs(iid)[0]
        im = Image.open(os.path.join(IMG_DIR, info["file_name"])).convert("RGB")
        W, H = im.size
        x = tf(im).unsqueeze(0)
        sz = torch.tensor([[W, H]])

        # BEFORE: Vanilla (3/3 layers, gamma=1.0)
        dec.entropy_threshold = -1.0
        ob = model(x)
        ms_b = 1000 * _t["d"]
        post.loc_calibration_gamma = 1.0
        rb = post(ob, sz)[0]
        dets_before.extend(to_coco_dets(iid, rb))
        ms_b_list.append(ms_b)

        # AFTER: Extension 2 (theta=1.865) + Extension 3 (gamma=0.7)
        dec.entropy_threshold = THETA
        oa = model(x)
        ms_a = 1000 * _t["d"]
        used_l = dec.last_exit_layer
        post.loc_calibration_gamma = GAMMA
        ra = post(oa, sz)[0]
        dets_after.extend(to_coco_dets(iid, ra))
        ms_a_list.append(ms_a)
        layers_a.append(used_l)

        # Render side-by-side Before vs. After JPEG (fast PIL!)
        nb = int((rb["scores"] > 0.45).sum())
        na = int((ra["scores"] > 0.45).sum())
        p_left = draw_panel(im, rb, f"BEFORE (Original 3/3L) | {ms_b:.0f}ms | {nb} objs", (25, 118, 210))
        col_r = (0, 175, 80) if used_l < 3 else (230, 110, 0)
        p_right = draw_panel(im, ra, f"AFTER (L{used_l}/3, g=0.7) | {ms_a:.0f}ms | {na} objs", col_r)

        gap = 8
        comb = Image.new("RGB", (W * 2 + gap, p_left.height), (255, 255, 255))
        comb.paste(p_left, (0, 0))
        comb.paste(p_right, (W + gap, 0))
        comb.save(os.path.join(OUT_ALL, f"{iid:012d}_before_after.jpg"), quality=88)

        if (idx + 1) % 100 == 0:
            print(f"Processed {idx + 1}/{N_IMAGES} images ({time.time() - t0:.0f}s)")


def eval_coco(dets):
    E = COCOeval(gt, gt.loadRes(dets), "bbox")
    E.params.imgIds = img_ids
    E.evaluate(); E.accumulate(); E.summarize()
    names = ["AP", "AP50", "AP75", "AP_small", "AP_medium", "AP_large", "AR1", "AR10", "AR100"]
    return {n: round(100 * float(v), 2) for n, v in zip(names, E.stats[:9])}


summary = {
    "n_images": N_IMAGES,
    "before_vanilla": {**eval_coco(dets_before), "avg_layers": 3.0, "ms_decoder": round(float(np.mean(ms_b_list)), 1)},
    "after_ext2_ext3": {
        **eval_coco(dets_after),
        "avg_layers": round(float(np.mean(layers_a)), 3),
        "ms_decoder": round(float(np.mean(ms_a_list)), 1),
        "early_exit_pct": round(100.0 * sum(l < 3 for l in layers_a) / len(layers_a), 1),
    },
}
json.dump(summary, open(os.path.join(RES, "full_500_summary.json"), "w"), indent=2)
print("SUMMARY:", json.dumps(summary, indent=2))

# Clean up temporary downloaded raw files
shutil.rmtree(TMP, ignore_errors=True)
print(f"Saved ALL {len(os.listdir(OUT_ALL))} Before & After images to {OUT_ALL}")
