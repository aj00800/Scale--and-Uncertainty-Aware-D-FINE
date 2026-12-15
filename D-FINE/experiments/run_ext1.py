"""
Extension 1: Scale-Aware FDR loss -- real experiments.

(a) Loss-weight analysis on real COCO ground-truth boxes: how much of the
    localisation-loss weight goes to small / medium / large objects, with and
    without the scale-aware multiplier.
(b) Pilot fine-tune (CPU-friendly): starting from the pretrained D-FINE-N weights,
    fine-tune two identical copies for the same number of steps on a training split
    -- one with vanilla loss (alpha=0), one with Ext 1 (alpha=1.5) -- and compare
    AP / AP_small on a held-out split.

Outputs: results/ext1_results.json
"""

import json
import os
import random
import sys
import time

import numpy as np
import torch
import torch.nn as nn
import torchvision.transforms as T
from PIL import Image
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

from common import ROOT, load_model

sys.path.insert(0, ROOT)
from src.core import YAMLConfig  # noqa: E402
from src.data.dataset.coco_dataset import mscoco_category2label  # noqa: E402
from common import CONFIG  # noqa: E402

torch.set_num_threads(os.cpu_count())
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
RES = os.path.join(HERE, "results")
os.makedirs(RES, exist_ok=True)

ALPHA, TAU = 1.5, 0.05
STEPS = int(os.environ.get("EXT1_STEPS", 300))
BATCH = 4
LR = 1e-5

gt = COCO(os.path.join(DATA, "val_subset.json"))
ids = sorted(gt.getImgIds())
random.Random(0).shuffle(ids)
train_ids, test_ids = ids[:350], ids[350:]
results = {"alpha": ALPHA, "tau": TAU}

# ---------------- (a) loss-weight analysis ----------------
anns = [a for a in gt.dataset["annotations"] if not a.get("iscrowd", 0)]
img_wh = {im["id"]: (im["width"], im["height"]) for im in gt.dataset["images"]}
groups = {"small": [], "medium": [], "large": []}
for a in anns:
    W, H = img_wh[a["image_id"]]
    norm_area = (a["bbox"][2] / W) * (a["bbox"][3] / H)
    w = 1 + ALPHA * np.exp(-norm_area / TAU)
    g = "small" if a["area"] < 32**2 else ("medium" if a["area"] < 96**2 else "large")
    groups[g].append(w)
tot_v = sum(len(v) for v in groups.values())
tot_e = sum(sum(v) for v in groups.values())
results["weight_analysis"] = {
    g: dict(
        count=len(v),
        mean_w_scale=round(float(np.mean(v)), 3),
        share_vanilla=round(100 * len(v) / tot_v, 1),
        share_ext1=round(100 * sum(v) / tot_e, 1),
    )
    for g, v in groups.items()
}
print(results["weight_analysis"])

# ---------------- (b) pilot fine-tune ----------------
tf = T.Compose([T.Resize((640, 640)), T.ToTensor()])


def load(iid):
    info = gt.loadImgs(iid)[0]
    im = Image.open(os.path.join(DATA, "images", info["file_name"])).convert("RGB")
    W, H = im.size
    boxes, labels = [], []
    for a in gt.loadAnns(gt.getAnnIds(imgIds=iid, iscrowd=False)):
        x, y, w, h = a["bbox"]
        if w < 1 or h < 1:
            continue
        boxes.append([(x + w / 2) / W, (y + h / 2) / H, w / W, h / H])
        labels.append(mscoco_category2label[a["category_id"]])
    t = dict(boxes=torch.tensor(boxes, dtype=torch.float32).reshape(-1, 4),
             labels=torch.tensor(labels, dtype=torch.int64))
    return tf(im), t, torch.tensor([[W, H]])


train_data = [load(i) for i in train_ids]
test_data = {i: load(i) for i in test_ids}


def evaluate(model, post):
    model.eval()
    post.loc_calibration_gamma = 1.0
    dets = []
    with torch.no_grad():
        for iid, (x, _, size) in test_data.items():
            r = post(model(x.unsqueeze(0)), size)[0]
            for lab, box, sc in zip(r["labels"].tolist(), r["boxes"].tolist(), r["scores"].tolist()):
                x1, y1, x2, y2 = box
                dets.append(dict(image_id=iid, category_id=int(lab), bbox=[x1, y1, x2 - x1, y2 - y1], score=sc))
    E = COCOeval(gt, gt.loadRes(dets), "bbox")
    E.params.imgIds = list(test_data.keys())
    E.evaluate(); E.accumulate(); E.summarize()
    names = ["AP", "AP50", "AP75", "AP_small", "AP_medium", "AP_large"]
    return {n: round(100 * float(v), 2) for n, v in zip(names, E.stats[:6])}


def finetune(alpha):
    torch.manual_seed(0)
    model, post = load_model()
    crit = YAMLConfig(CONFIG).criterion
    crit.scale_aware_alpha, crit.scale_aware_tau = alpha, TAU
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=LR, weight_decay=1e-4)
    rng = random.Random(0)
    order = []
    log = []
    t0 = time.time()
    for step in range(STEPS):
        if not order:
            order = list(range(len(train_data)))
            rng.shuffle(order)
        batch = [train_data[order.pop()] for _ in range(BATCH) if order]
        x = torch.stack([b[0] for b in batch])
        tg = [b[1] for b in batch]
        model.train()
        for m in model.modules():  # keep BatchNorm statistics frozen (tiny batches)
            if isinstance(m, nn.BatchNorm2d):
                m.eval()
        losses = crit(model(x, targets=tg), tg)
        loss = sum(losses.values())
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 0.1)
        opt.step()
        if step % 25 == 0:
            log.append(dict(step=step, loss=float(loss), loss_fgl=float(losses["loss_fgl"])))
            print(f"alpha={alpha} step {step} loss {float(loss):.3f} ({time.time() - t0:.0f}s)")
    return evaluate(model, post), log, time.time() - t0


pre_model, pre_post = load_model()
results["pretrained_test"] = evaluate(pre_model, pre_post)
results["steps"], results["batch"], results["lr"] = STEPS, BATCH, LR
results["train_images"], results["test_images"] = len(train_ids), len(test_ids)
for name, a in [("vanilla", 0.0), ("ext1", ALPHA)]:
    metrics, log, secs = finetune(a)
    results[name] = dict(metrics=metrics, loss_log=log, train_seconds=round(secs))
    print(name, metrics)

json.dump(results, open(os.path.join(RES, "ext1_results.json"), "w"), indent=2)
print(json.dumps({k: v for k, v in results.items() if k not in ("vanilla", "ext1")}, indent=2))
print("vanilla", results["vanilla"]["metrics"])
print("ext1", results["ext1"]["metrics"])
