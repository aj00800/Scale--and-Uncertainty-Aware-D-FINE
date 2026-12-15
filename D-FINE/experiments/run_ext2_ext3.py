"""
Extensions 2 and 3: real before/after evaluation on a 500-image COCO val2017 subset
using the official pretrained D-FINE-N weights (no retraining).

Outputs: results/ext23_results.json
"""

import json
import os
import time

import numpy as np
import torch
import torchvision.transforms as T
from PIL import Image
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

from common import decoder_of, load_model

torch.set_num_threads(os.cpu_count())
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
RES = os.path.join(HERE, "results")
os.makedirs(RES, exist_ok=True)

gt = COCO(os.path.join(DATA, "val_subset.json"))
img_ids = sorted(gt.getImgIds())
model, post = load_model()
dec = decoder_of(model)
tf = T.Compose([T.Resize((640, 640)), T.ToTensor()])

# preload tensors so timing measures only the model
inputs = {}
for iid in img_ids:
    info = gt.loadImgs(iid)[0]
    im = Image.open(os.path.join(DATA, "images", info["file_name"])).convert("RGB")
    inputs[iid] = (tf(im).unsqueeze(0), torch.tensor([[im.width, im.height]]))

# time the decoder (DFINETransformer) separately from the whole model
_t = {}
model.decoder.register_forward_pre_hook(lambda m, i: _t.__setitem__("s", time.perf_counter()))
model.decoder.register_forward_hook(lambda m, i, o: _t.__setitem__("d", time.perf_counter() - _t["s"]))


def run_model(entropy_threshold=-1.0):
    dec.entropy_threshold = entropy_threshold
    dec.entropy_log = []
    outs, layers, t_total, t_dec = {}, [], [], []
    with torch.no_grad():
        for _ in range(3):  # warm-up
            model(inputs[img_ids[0]][0])
        for iid in img_ids:
            s = time.perf_counter()
            o = model(inputs[iid][0])
            t_total.append(time.perf_counter() - s)
            t_dec.append(_t["d"])
            layers.append(dec.last_exit_layer)
            outs[iid] = o
    return outs, dict(
        avg_layers=float(np.mean(layers)),
        layer_hist={int(k): int(v) for k, v in zip(*np.unique(layers, return_counts=True))},
        ms_total=1000 * float(np.mean(t_total)),
        ms_decoder=1000 * float(np.mean(t_dec)),
    ), list(dec.entropy_log)


def evaluate(outs, gamma=1.0):
    post.loc_calibration_gamma = gamma
    dets = []
    with torch.no_grad():
        for iid, o in outs.items():
            r = post(o, inputs[iid][1])[0]
            for lab, box, sc in zip(r["labels"].tolist(), r["boxes"].tolist(), r["scores"].tolist()):
                x1, y1, x2, y2 = box
                dets.append(dict(image_id=iid, category_id=int(lab), bbox=[x1, y1, x2 - x1, y2 - y1], score=sc))
    E = COCOeval(gt, gt.loadRes(dets), "bbox")
    E.params.imgIds = img_ids
    E.evaluate(); E.accumulate(); E.summarize()
    names = ["AP", "AP50", "AP75", "AP_small", "AP_medium", "AP_large", "AR1", "AR10", "AR100"]
    return {n: round(100 * float(v), 2) for n, v in zip(names, E.stats[:9])}


results = {"n_images": len(img_ids), "n_boxes": len(gt.getAnnIds(imgIds=img_ids))}

# ---- Baseline (all 3 decoder layers) ----
base_outs, base_speed, _ = run_model(-1.0)
results["baseline"] = {**evaluate(base_outs, 1.0), **base_speed}

# ---- Extension 3: gamma sweep (same model outputs, only re-ranking) ----
results["ext3"] = {}
for g in [1.0, 0.9, 0.8, 0.7, 0.6, 0.5]:
    results["ext3"][str(g)] = evaluate(base_outs, g)

# ---- Extension 2: probe entropy distribution, then threshold sweep ----
_, _, log = run_model(1e9)  # always exits at layer 1 -> logs layer-1 entropies
l1 = np.array([e for (l, e) in log if l == 1 and np.isfinite(e)])
results["layer1_entropy_percentiles"] = {p: float(np.percentile(l1, p)) for p in [5, 10, 25, 50, 75, 90, 95]}
thresholds = sorted({round(float(np.percentile(l1, p)), 3) for p in [10, 25, 50, 75, 90]} | {1e9})
results["ext2"] = []
for th in thresholds:
    outs, speed, log = run_model(th)
    row = {"threshold": th, **evaluate(outs, 1.0), **speed}
    results["ext2"].append(row)
    print(row)

json.dump(results, open(os.path.join(RES, "ext23_results.json"), "w"), indent=2)
print(json.dumps(results, indent=2))
