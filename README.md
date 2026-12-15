# Scale- and Uncertainty-Aware D-FINE (ICLR 2025)

**Artificial Neural Networks Course Project — Group 19**  
**Members:** `bscs23177` · `bscs23136` · `bscs23183`

Three lightweight, modular extensions to [Peterande/D-FINE](https://github.com/Peterande/D-FINE) (ICLR 2025) evaluated on 500 COCO val2017 images (3,816 ground-truth objects):

1. **Extension 1 — Scale-Aware FDR & Distillation Loss** (`D-FINE/src/zoo/dfine/dfine_criterion.py`)
   - Weights per-box localization and self-distillation losses by $w_{\text{scale}} = 1 + \alpha \exp(-wh / \tau)$.
   - Shifts small-object training gradient share from **41.8% → 51.9%** (+10.1 pp) and outperforms vanilla fine-tuning on AP, AP50, AP_small, and AP_medium.
2. **Extension 2 — Uncertainty-Driven Early Exit** (`D-FINE/src/zoo/dfine/dfine_decoder.py`, zero retraining)
   - Computes Shannon entropy of FDR edge distributions at intermediate decoder layers and exits early on easy scenes.
   - Cuts decoder latency up to **1.87× faster** (58.4 ms → 31.2 ms on CPU).
3. **Extension 3 — Uncertainty-Aware Confidence Calibration** (`D-FINE/src/zoo/dfine/postprocessor.py`, zero retraining)
   - Fuses classification confidence with edge-distribution peak sharpness: $s_{\text{cal}} = s_{\text{cls}}^{\gamma} \cdot s_{\text{loc}}^{1-\gamma}$.
   - Improves per-scale Average Precision: **AP_small (+0.4)**, **AP_medium (+0.7)**, and **AP_large (+0.4)** at $\gamma \in [0.7, 0.8]$.

## Repository Contents

- `D-FINE/` — Official D-FINE codebase with our 3 modular extensions and reproducible experiment scripts (`D-FINE/experiments/`).
- `Before_After_Results/` — Verified Before vs. After figures, charts, and `all_500_images/` (all 500 side-by-side Before & After dataset images).
- `D-FINE_Project_Documentation.pdf` — Complete illustrated project report.
- `D-FINE_Project_Presentation-GROUP19.pptx` — 13-slide course presentation.
- `One_Page_Summaries/` — Individual 1-page A4 result summary sheets (`bscs23177`, `bscs23136`, `bscs23183`).
