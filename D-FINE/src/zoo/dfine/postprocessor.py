"""
Copied from RT-DETR (https://github.com/lyuwenyu/RT-DETR)
Copyright(c) 2023 lyuwenyu. All Rights Reserved.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision

from ...core import register

__all__ = ["DFINEPostProcessor"]


def mod(a, b):
    out = a - a // b * b
    return out


@register()
class DFINEPostProcessor(nn.Module):
    __share__ = ["num_classes", "use_focal_loss", "num_top_queries", "remap_mscoco_category"]

    def __init__(
        self,
        num_classes=80,
        use_focal_loss=True,
        num_top_queries=300,
        remap_mscoco_category=False,
        # ── Extension 3: Uncertainty-Aware Confidence Calibration ───────────
        # gamma=1.0  → pure classification score (vanilla D-FINE behaviour)
        # gamma=0.7  → 70% cls × 30% localization sharpness (recommended)
        # Tune via ablation sweep: {1.0, 0.8, 0.7, 0.5}
        loc_calibration_gamma: float = 1.0,
        reg_max: int = 32,
    ) -> None:
        super().__init__()
        self.use_focal_loss = use_focal_loss
        self.num_top_queries = num_top_queries
        self.num_classes = int(num_classes)
        self.remap_mscoco_category = remap_mscoco_category
        self.deploy_mode = False
        self.loc_calibration_gamma = loc_calibration_gamma
        self.reg_max = reg_max

    def extra_repr(self) -> str:
        return f"use_focal_loss={self.use_focal_loss}, num_classes={self.num_classes}, num_top_queries={self.num_top_queries}"

    # def forward(self, outputs, orig_target_sizes):
    def forward(self, outputs, orig_target_sizes: torch.Tensor):
        logits, boxes = outputs["pred_logits"], outputs["pred_boxes"]
        # orig_target_sizes = torch.stack([t["orig_size"] for t in targets], dim=0)

        bbox_pred = torchvision.ops.box_convert(boxes, in_fmt="cxcywh", out_fmt="xyxy")
        bbox_pred *= orig_target_sizes.repeat(1, 2).unsqueeze(1)

        # ── Extension 3: Uncertainty-Aware Confidence Calibration ─────────
        # Compute localization sharpness s_loc from edge distributions if
        # pred_corners is available (added to the inference output dict above).
        # s_loc = mean over 4 edges of the peak probability bin.
        # s_calibrated = s_cls^γ · s_loc^(1-γ)
        if self.loc_calibration_gamma < 1.0 and "pred_corners" in outputs:
            pred_corners = outputs["pred_corners"]   # [B, Q, 4*(reg_max+1)]
            B, Q, _ = pred_corners.shape
            prob = F.softmax(
                pred_corners.reshape(B, Q, 4, self.reg_max + 1), dim=-1
            )  # [B, Q, 4, K]
            s_loc = prob.max(dim=-1)[0].mean(dim=-1, keepdim=True)  # [B, Q, 1]
            # s_cls is computed below; fuse after sigmoid for focal case
            gamma = self.loc_calibration_gamma
        else:
            s_loc = None
            gamma = 1.0

        if self.use_focal_loss:
            scores = F.sigmoid(logits)
            # ── Extension 3: fuse localization sharpness ──────────────────
            if s_loc is not None:
                scores = (scores ** gamma) * (s_loc ** (1.0 - gamma))
            scores, index = torch.topk(scores.flatten(1), self.num_top_queries, dim=-1)
            # TODO for older tensorrt
            # labels = index % self.num_classes
            labels = mod(index, self.num_classes)
            index = index // self.num_classes
            boxes = bbox_pred.gather(
                dim=1, index=index.unsqueeze(-1).repeat(1, 1, bbox_pred.shape[-1])
            )

        else:
            scores = F.softmax(logits)[:, :, :-1]
            scores, labels = scores.max(dim=-1)
            if scores.shape[1] > self.num_top_queries:
                scores, index = torch.topk(scores, self.num_top_queries, dim=-1)
                labels = torch.gather(labels, dim=1, index=index)
                boxes = torch.gather(
                    boxes, dim=1, index=index.unsqueeze(-1).tile(1, 1, boxes.shape[-1])
                )

        # TODO for onnx export
        if self.deploy_mode:
            return labels, boxes, scores

        # TODO
        if self.remap_mscoco_category:
            from ...data.dataset import mscoco_label2category

            labels = (
                torch.tensor([mscoco_label2category[int(x.item())] for x in labels.flatten()])
                .to(boxes.device)
                .reshape(labels.shape)
            )

        results = []
        for lab, box, sco in zip(labels, boxes, scores):
            result = dict(labels=lab, boxes=box, scores=sco)
            results.append(result)

        return results

    def deploy(
        self,
    ):
        self.eval()
        self.deploy_mode = True
        return self
