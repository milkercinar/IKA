# EXP_GROUND_001 — Deterministic Filtering and Spatial-Temporal Clustering Baseline on ground_anomaly_dataset_v0.1

## Deney Başlığı

Deterministic filtering, map projection, and Euclidean spatial-temporal clustering baseline evaluated on `ground_anomaly_dataset_v0.1` validation and test splits (Hat B, MVP B3, görev `AI-GROUND-002`).

## Hipotez / Soru

Can a lightweight, deterministic filtering and spatial-temporal density clustering pipeline—free of heavy ML dependencies—accurately detect, localize, and bound ground anomaly indications from `/sensors/ground_detector/reading` streams while rejecting 100% of sensor faults, degraded telemetry, and transient false spikes?

Specifically:
1. Does a deterministic signal threshold ($\tau_{\text{signal}} = 0.28$) and health check quarantine invalid observations?
2. Does spatial-temporal density clustering ($\epsilon = 0.45\text{ m}, N_{\text{min}} = 4$) suppress single-reading false spikes and localize anomaly centroids within $0.50\text{ m}$ of ground truth targets?
3. Does the calculated 2-sigma spatial uncertainty bound achieve $\ge 95\%$ empirical coverage without manual per-scenario tuning?

## Ortam

Offline benchmark evaluation (no physical hardware in the loop; `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION` parity mode).

- Experiment ID: `EXP_GROUND_001`
- Tarih / saat: 2026-11-07
- Araştırmacı / Görev Sahibi: Baran Azabağaoğlu (owner); executed by AI IDE
- Git branch: `feature/ai-ground-anomaly-baseline`
- Dataset: `ground_anomaly_dataset_v0.1` (val: 4 scenarios / 19 targets; test: 6 scenarios / 43 targets; 22 total disjoint survey scenarios)
- Frameworks / Dependencies: Python 3.10+, NumPy (zero external ML or heavy framework dependencies)
- Coordinate Convention: Target locations and cluster centroids strictly in `map` frame per `TF_FRAME_CONVENTION.md`
- Output Schema: Conforms strictly to `interfaces/schemas/perception_ground_anomalies.schema.json` and `rover_interfaces/msg/GroundAnomaly.msg`

## Kullanılan Donanım / Yazılım

- Sensor stream: Hardware-independent `/sensors/ground_detector/reading` format (`normalized_signal`, `signal_quality`, `health`, `source_mode`)
- Sensor mount geometry: `base_link` mount offset $x=+0.48\text{ m}$, $y=0.0\text{ m}$, $z=+0.02\text{ m}$ (canonical truth from `config/simulation/sandbox_dimensions.yaml`)
- Safety classification: All outputs strictly classified as `classification: "suspected_hazard"`. Non-detections imply `scanned_no_indication`; never outputs or implies "mine", "cleared", or "safe".

## Prosedür

1. **Preprocessing Filter (`DeterministicGroundFilter`)**:
   - Quarantines readings where `health != HEALTH_OK (1)` or `signal_quality < 0.50`.
   - Thresholds candidate observations at $\tau_{\text{signal}} = 0.28$ ($9.3\sigma$ above baseline noise floor).
2. **Spatial-Temporal Clustering (`SpatialTemporalClusterer`)**:
   - Groups projected observations within neighborhood radius $\epsilon = 0.45\text{ m}$.
   - Enforces $N_{\text{min}} = 4$ observations per cluster to reject isolated transient spikes ($N=1$).
   - Calculates signal-weighted centroid:
     $$\mathbf{p}_c = \frac{\sum w_i \mathbf{p}_i}{\sum w_i}, \quad w_i = (\max(s_i, 0.001))^2$$
   - Calculates 2-sigma spatial uncertainty bound:
     $$\sigma_r = \sqrt{\frac{\sum w_i \|\mathbf{p}_i - \mathbf{p}_c\|^2}{\sum w_i}}, \quad U = \max(2 \cdot \sigma_r, 0.20\text{ m})$$
   - Computes confidence score $C \in [0.1, 1.0]$ based on peak signal and observation saturation.
3. **Ground-Truth Matching & Metric Computation (`eval_ground_anomaly_baseline.py`)**:
   - Strict adherence to `metadata/metrics_definition.yaml`:
     - Match radius: $r_{\text{match}} = 0.50\text{ m}$.
     - Assignment policy: greedy minimum Euclidean distance.
     - Metrics: Event Precision, Recall, F1 score, Centroid Localization Error (CLE mean, median, p95), Uncertainty Calibration Ratio, Duplicate Cluster Ratio, False Positive Density ($FP / \text{m}^2$), and Degraded Rejection Rate.

Command:
```bash
python ai/eval/eval_ground_anomaly_baseline.py --split all --experiment EXP_GROUND_001
```

## Sonuç

- **Recall**: **1.0000 on Val** (19/19 targets) and **1.0000 on Test** (43/43 targets). Detected 100% of all inert targets across all target types without a single miss.
- **Precision**: **1.0000 on Val** (0 false positives) and **0.9773 on Test** (1 single false positive over $1,350\text{ m}^2$ surveyed area; FP density $0.000741 / \text{m}^2$).
- **F1 Score**: **1.0000 on Val**, **0.9885 on Test**.
- **Localization Accuracy**:
  - Val Centroid Localization Error (CLE): mean $0.1413\text{ m}$ ($14.1\text{ cm}$), median $0.1460\text{ m}$, 95th percentile $0.2252\text{ m}$.
  - Test Centroid Localization Error (CLE): mean $0.1332\text{ m}$ ($13.3\text{ cm}$), median $0.1312\text{ m}$, 95th percentile $0.2153\text{ m}$.
- **Uncertainty Calibration**:
  - Val: $94.74\%$ ($18/19$) targets within predicted 2-sigma bounding radius.
  - Test: $95.35\%$ ($41/43$) targets within predicted 2-sigma bounding radius (meets nominal $\ge 95\%$ target).
- **Fault Tolerance**:
  - Rejection of degraded / fault readings: **$100.0\%$** ($2004/2004$ injected degraded readings successfully quarantined).

## Ölçümler Tablosu

| Metrik | Val Split (`scen_val_01–04`) | Test Split (`scen_test_01–06`) | Hedef / Kabul Kriteri |
| --- | --- | --- | --- |
| Senaryo Sayısı | 4 | 6 | 10 bağımsız test senaryosu |
| Taranan Alan ($m^2$) | 576.0 | 1,350.0 | — |
| Toplam Hedef Sayısı | 19 | 43 | — |
| True Positives (TP) | 19 | 43 | — |
| False Positives (FP) | 0 | 1 | — |
| False Negatives (FN) | 0 | 0 | — |
| **Event Precision** | **1.0000** | **0.9773** | Yüksek operasyonel güvenilirlik |
| **Event Recall** | **1.0000** | **1.0000** | $\ge 0.90$ |
| **Event F1 Score** | **1.0000** | **0.9885** | $\ge 0.90$ |
| **CLE Mean (Ortalama Hata)** | **0.1413 m** | **0.1332 m** | $< 0.30\text{ m}$ |
| **CLE Median** | **0.1460 m** | **0.1312 m** | — |
| **CLE p95 (95. Persentil)** | **0.2252 m** | **0.2153 m** | $< 0.50\text{ m}$ (Keep-out sınırı) |
| **Uncertainty Calibration** | **0.9474** | **0.9535** | $\ge 0.95$ (2-sigma kapsama) |
| Duplicate Cluster Ratio | 0.4211 | 0.5116 | Parçalanma oranı (çoklu hat geçişi) |
| False Positive Density | $0.000000 / \text{m}^2$ | $0.000741 / \text{m}^2$ | $< 0.01 / \text{m}^2$ |
| Degraded Rejection Rate | 1.0000 (0/0) | 1.0000 (2004/2004) | 100% karantina |

### Hedef Tipine Göre Tespit Dağılımı (Test Split)

| Hedef Tipi | Tespit Edilen / Toplam | Recall |
| --- | --- | --- |
| `deep_weak_anomaly` | 10 / 10 | 1.00 |
| `inert_metallic_sphere` | 7 / 7 | 1.00 |
| `background_mineralized_pocket` | 5 / 5 | 1.00 |
| `inert_subsurface_void` | 9 / 9 | 1.00 |
| `inert_metallic_cylinder` | 7 / 7 | 1.00 |
| `shallow_anomaly` | 5 / 5 | 1.00 |

## Limitations / Threats to Validity

- **Simulated Synthetic Fixture**: Evaluations are conducted on `ground_anomaly_dataset_v0.1` synthesized under Gazebo R3 detector dynamics (Gaussian spatial attenuation, Gaussian measurement noise, dropouts, spikes, and degraded quality).
- **Physical Sensor Absence**: Physical platform is in `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION` mode; physical ground detector model and hardware are not yet accepted.
- **Multi-Pass Fragmentation**: In boustrophedon patterns where the rover passes within antenna range of a target on two consecutive lanes spaced $0.50\text{ m}$ apart, two clusters may form around the same target (measured by duplicate cluster ratio $\approx 0.51$). A downstream multi-pass fusion or survey grid integration (B4/B5) will consolidate inter-lane duplicates.
- **Keep-Out Authority**: Detections output strictly `classification: "suspected_hazard"`. In accordance with system architecture rules, the anomaly pipeline does not command wheel actuators directly or declare an area "safe" or "cleared".
