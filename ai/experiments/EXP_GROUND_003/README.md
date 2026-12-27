# EXP_GROUND_003 — Lightweight Pure-NumPy ML Nuisance Classifier (MVP B6)

## Deney Başlığı

Optional ML stage (Hat B, MVP B6, `AI-GROUND-005`): Pure-NumPy L2-regularized Logistic Regression classifier trained on `ground_anomaly_dataset_v0.1` `train` split to separate localized inert targets from broad, flat natural geological disturbances (`background_mineralized_pocket`).

## Güvenlik Sınırı (Safety Invariant)

Per `docs/06_ai_perception/GROUND_ANOMALY_PIPELINE.md` and `AGENTS.md`:
- The B6 classifier **never erases raw readings or clusters** from audit logs.
- It **never declares a cell or area "safe" or "cleared"**.
- It outputs an inert-likelihood probability $p_{\text{inert}} \in [0, 1]$ used solely to distinguish high-priority `suspected_hazard` alerts from `low_priority_geological_nuisance` clusters.

## Metodoloji (Zero Test Peeking)

1. **Upstream Stage:** Consolidated clusters from `EXP_GROUND_002` ($\tau_{\text{signal}} = 0.28$, $\epsilon = 0.45\text{ m}$, $N_{\min} = 4$, `merge_radius_m = 0.55 m`).
2. **Features (6 interpretable spatial-signal statistics):**
   - `peak_signal`, `mean_signal`, `p90_signal`, `std_signal`, `peak_over_uncertainty`, `log1p_obs_count`.
3. **Training (`train` only):**
   - Class-balanced L2-regularized Logistic Regression (`l2_reg = 0.5`, z-score standardized on `train` only) trained on 36 consolidated `train` clusters (27 inert, 9 nuisance/FP).
   - Learned weights: `mean_signal (+1.353)`, `p90_signal (+1.258)`, `std_signal (+1.006)`, `peak_signal (+0.837)`, `log1p_obs_count (+0.118)`, `peak_over_uncertainty (+0.107)`.
4. **Threshold Selection (`val` only):**
   - Swept $\tau_{\text{cls}} \in [0.20, 0.85]$ on `val` (16 inert, 3 nuisance pockets) maximizing `(event_recall, event_f1)` $\rightarrow$ selected `threshold = 0.2000`.
5. **Single Holdout Evaluation (`test`):**
   - Frozen model ([`model_b6_logreg_v0.1.json`](model_b6_logreg_v0.1.json)) evaluated **once** on unseen `test` (6 scenarios, 38 inert targets, 5 mineralized pockets, $1,350\text{ m}^2$).

Command:
```bash
python ai/eval/eval_ground_classifier_b6.py
```

## Sonuçlar: B3 (`EXP_GROUND_001`) → Consolidation (`EXP_GROUND_002`) → B6 ML (`EXP_GROUND_003`)

| Metrik (Test Split — 38 İnert Hedef, 5 Mineral Cebi) | `EXP_GROUND_001` (B3) | `EXP_GROUND_002` (Merge) | `EXP_GROUND_003` (B6 ML) | `EXP_GROUND_003` Val |
| :--- | :---: | :---: | :---: | :---: |
| **Inert Event Precision** | 0.8636 | 0.8780 | **0.9231** | **1.0000** |
| **Inert Event Recall** | 1.0000 (38/38) | 0.9474 (36/38) | **0.9474** (36/38) | **0.8750** (14/16) |
| **Inert Event F1 Score** | 0.9268 | 0.9114 | **0.9351** | **0.9333** |
| **Operator Screen Precision** | 0.5758 | 0.8780 | **0.9231** | **1.0000** |
| **Yüksek Öncelikli İşaret / İnert Hedef** | 66 (1.74) | 41 (1.08) | **39 (1.03)** | **14 (0.88)** |
| **Nuisance Trigger Rate (Mineral Cebi)** | 1.00 (5/5) | 0.80 (4/5) | **0.60** (3/5) | **0.00** (0/3) |
| Duplicate Cluster Ratio | 0.5789 | **0.0000** | **0.0000** | **0.0000** |
| CLE Mean (Inert) | 13.2 cm | **7.5 cm** | **7.5 cm** | **9.5 cm** |
| Uncertainty Calibration | 0.9737 | **1.0000** | **1.0000** | **1.0000** |

## Bulgular ve Sınırlar

- **Sıfır Ekstra Recall Kaybı (Test):** B6 sınıflandırıcı, `test` üzerinde `EXP_GROUND_002`'nin yakaladığı `36/38` inert hedefin **tamamını korurken** 2 doğal mineral cebini düşük öncelikli nuisance olarak ayırıp Test Inert Precision'ı `0.8780 → 0.9231`'e ve Inert F1'i `0.9114 → 0.9351`'e (tüm serideki en yüksek F1) çıkardı.
- **Val Ödünleşimi:** `val` üzerinde 3/3 mineral cebinin tamamı elenirken (`Precision = 1.0000`), zayıf bir derin hedef eşik altında kalarak `val` recall `15/16 → 14/16` (`0.8750`) oldu.
- **Bağımlılık Yok:** Model tamamen saf NumPy ile çalışır, eğitilmiş ağırlıklar 1 KB JSON olarak sürüm kontrollüdür; GPU veya harici ML çerçevesi gerektirmez.
- **Sentetik Veri Sınırı:** Ağırlıklar `ground_anomaly_dataset_v0.1` sentetik verisinde eğitilmiştir; gerçek fiziksel zemin dedektörü geldiğinde fiziksel inert bench verisiyle yeniden eğitilmelidir.
