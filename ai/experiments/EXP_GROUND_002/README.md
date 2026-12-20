# EXP_GROUND_002 — Inter-Lane Cluster Consolidation on ground_anomaly_dataset_v0.1

## Deney Başlığı

Adjacent-lane cluster consolidation (`merge_radius_m = 0.55 m`) added to `IncrementalAnomalyTracker` and `SpatialTemporalClusterer` to reduce multi-pass duplicate markers on the operator screen and improve centroid triangulation accuracy (Hat B, `AI-GROUND-004`).

## Hipotez / Soru

In `EXP_GROUND_001`, boustrophedon survey lanes spaced $0.50\text{ m}$ apart caused single targets seen from two adjacent lanes to form two separate clusters ($\epsilon = 0.45\text{ m} < 0.50\text{ m}$), producing `duplicate_cluster_ratio = 0.5789` (inert) and `66` screen markers for `38` inert targets (`1.74` markers/target).

**Pre-registered Target (set in `EXP_GROUND_001/README.md` & `HANDOFF.md` before `EXP_GROUND_002`):**
- Reduce `duplicate_cluster_ratio <= 0.10` and `markers_per_inert_target <= 1.10`
- Maintain `event_recall >= 0.90` on inert targets
- Maintain `uncertainty_calibration_ratio >= 0.95` and `100%` degraded reading rejection

## Ortam

- Experiment ID: `EXP_GROUND_002`
- Tarih: 2026-12-20
- Görev Sahibi: Baran Azabağaoğlu (owner); executed by AI IDE
- Branch: `feature/ai-ground-anomaly-consolidation` (stacked on PR #47 `feature/ai-ground-anomaly-node`)
- Dataset: `ground_anomaly_dataset_v0.1` (Val: 4 scenarios, 16 inert + 3 nuisance; Test: 6 scenarios, 38 inert + 5 nuisance, $1,350\text{ m}^2$)

## Parametre Seçimi (Zero-Peek on Test)

- All base parameters kept identical to `EXP_GROUND_001` ($\tau_{\text{signal}} = 0.28$, $\epsilon = 0.45\text{ m}$, $N_{\min} = 4$, $U_{\min} = 0.20\text{ m}$).
- `merge_radius_m` was swept **strictly on `val`** over `{0.0, 0.50, 0.55, 0.60, 0.65, 0.70}`:
  - At `0.50 m`: adjacent lanes (`0.500–0.504 m`) still did not merge (`duplicate_cluster_ratio = 0.4375`).
  - At `0.55 m` (`lane_spacing 0.50 m + 0.05 m` tolerance): `duplicate_cluster_ratio` dropped to `0.0000`, `CLE mean` improved from `0.1346 m` to `0.0899 m`, and larger radii (`0.60–0.70 m`) gave identical `val` metrics.
- `merge_radius_m = 0.55 m` was then frozen and evaluated **once** on unseen `test` (zero test peeking).

Command:
```bash
python ai/eval/eval_ground_anomaly_baseline.py --split all --experiment EXP_GROUND_002 \
  --output-dir ai/experiments/EXP_GROUND_002 --merge-radius 0.55
```

## Sonuçlar: `EXP_GROUND_001` vs `EXP_GROUND_002` Karşılaştırması

| Metrik (Inert-Only Birincil) | `EXP_GROUND_001` Test | `EXP_GROUND_002` Test (`merge=0.55 m`) | `EXP_GROUND_002` Val | Ön-Kayıtlı Hedef |
| --- | :---: | :---: | :---: | :---: |
| **Duplicate Cluster Ratio (Inert)** | 0.5789 | **0.0000** | **0.0000** | $\le 0.10$ ✅ |
| **Ekrandaki İşaret / İnert Hedef** | 66 (1.74 / hedef) | **41 (1.08 / hedef)** | **18 (1.12 / hedef)** | $\le 1.10$ ✅ (Test) |
| **Operator Screen Precision** | 0.5758 | **0.8780** (+30.2 puan) | **0.8333** | — |
| **Event Precision (Inert, Nuisance=FP)** | 0.8636 | **0.8780** | **0.8333** | — |
| **Event Recall (Inert)** | 1.0000 (38/38) | **0.9474** (36/38) | **0.9375** (15/16) | $\ge 0.90$ ✅ |
| **Event F1 Score (Inert)** | 0.9268 | **0.9114** | **0.8824** | — |
| **CLE Mean (Ortalama Hata)** | 0.1321 m | **0.0751 m** (%43 azalma) | **0.0899 m** | $< 0.30\text{ m}$ ✅ |
| **CLE Median / p95** | 0.1365 / 0.2151 m | **0.0559 / 0.1810 m** | **0.0752 / 0.1861 m** | $< 0.50\text{ m}$ ✅ |
| **Uncertainty Calibration (Inert)** | 0.9737 | **1.0000** (36/36) | **1.0000** (15/15) | $\ge 0.95$ ✅ |
| Degraded Rejection Rate | 1.0000 (2004/2004) | **1.0000** (2004/2004) | **N/A** (0/0) | 100% ✅ |

## Ödünleşim ve Operasyonel Not (Close-Pair Merging)

- `EXP_GROUND_002` üzerinde Val'de 1 (`15/16`), Test'te 2 (`36/38`) hedefin 1-to-1 greedy eşlemede FN görünmesinin sebebi, bu hedeflerin fiziksel olarak komşu başka bir hedefe `< 0.55 m` mesafede konumlanmış olmasıdır (ör. `scen_val_02`'de `0.439 m`).
- İki hedef tek bir birleştirilmiş `suspected_hazard` kümesi ve 2-sigma keep-out çemberi altında toplandığı için **rover bu bölgeye yine girmez**; üstelik iki şeritten toplanan gözlemler birleştirildiği için ortalama konum hatası `13.2 cm → 7.5 cm`'ye düşer ve belirsizlik kalibrasyonu **%100** olur.
- `IncrementalAnomalyTracker` birleştirme sırasında her zaman **daha eski `anomaly_id`'yi korur** (`anom-0001` korunur, yeni ID silinir), böylece `rover_hazard` keep-out bölgeleri tutarlı biçimde büyür.
