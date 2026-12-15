"""
Shared helpers for the extension experiments.
Loads the pretrained D-FINE-N model (eval mode, NOT deploy mode, so that the
intermediate decoder heads are kept for Extension 2 early exit).
"""

import os
import sys

import torch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from src.core import YAMLConfig  # noqa: E402

CONFIG = os.path.join(ROOT, "configs", "dfine", "dfine_hgnetv2_n_coco.yml")
WEIGHTS = os.path.join(ROOT, "weights", "dfine_n_coco.pth")


def load_model():
    cfg = YAMLConfig(CONFIG)
    if "HGNetv2" in cfg.yaml_cfg:
        cfg.yaml_cfg["HGNetv2"]["pretrained"] = False
    ckpt = torch.load(WEIGHTS, map_location="cpu")
    state = ckpt["ema"]["module"] if "ema" in ckpt else ckpt["model"]
    model = cfg.model
    model.load_state_dict(state)
    model.eval()
    post = cfg.postprocessor
    post.eval()
    return model, post


def decoder_of(model):
    """The inner TransformerDecoder that holds the Extension-2 settings."""
    return model.decoder.decoder
