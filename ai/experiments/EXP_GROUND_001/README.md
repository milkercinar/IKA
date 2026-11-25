# EXP_GROUND_001 — Deterministic Filtering and Spatial-Temporal Clustering Baseline on ground_anomaly_dataset_v0.1

## Deney Başlığı

Deterministic filtering, map projection, and Euclidean spatial-temporal clustering baseline evaluated on `ground_anomaly_dataset_v0.1` validation and test splits (Hat B, MVP B3, görev `AI-GROUND-002`).

## Hipotez / Soru

Can a lightweight, deterministic filtering and spatial-temporal density clustering pipeline—free of heavy ML dependencies—accurately detect, localize, and bound ground anomaly indications from `/sensors/ground_detector/reading` streams while rejecting 100% of sensor faults, degraded telemetry, and transient false spikes?

Specifically:
1. Does a deterministic signal threshold ($\tau_{\text{signal}} = 0.28$) and health check quarantine invalid observations?
2. Does spatial-temporal density clustering ($\epsilon = 0.45\text{ m}, N_{\text{min}} = 4$) suppress single-reading false spikes and localize inert anomaly centroids within $0.50\text{ m}$ of ground truth targets?
3. What is the nuisance alarm impact of natural geological disturbances (`background_mineralized_pocket`) and multi-pass cluster fragmentation (`duplicate_cluster_ratio`) on the operator display?
4. Does the calculated 2-sigma spatial uncertainty bound achieve $\ge 95\%$ empirical coverage?

## Ortam

Offline benchmark evaluation (no physical hardware in the loop; `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION` parity mode).

- Experiment ID: `EXP_GROUND_001`
- Tarih / saat: 2026-11-27 (PR #19 review güncellemeleri sonrası final koşu)
- Araştırmacı / Görev Sahibi: Baran Azabağaoğlu (owner); executed by AI IDE
- Git branch: `feature/ai-ground-anomaly-baseline`
- Dataset: `ground_anomaly_dataset_v0.1`
  - **Val split:** 4 scenarios (`scen_val_01–04`), 16 inert targets + 3 `background_mineralized_pocket` disturbances (19 total entries)
  - **Test split:** 6 scenarios (`scen_test_01–06`), 38 inert targets + 5 `background_mineralized_pocket` disturbances (43 total entries)
- Frameworks / Dependencies: Python 3.10+, NumPy (zero external ML or heavy framework dependencies)
- Coordinate Convention: Target locations and cluster centroids strictly in `map` frame per `TF_FRAME_CONVENTION.md`
- Output Schema: Conforms strictly to `interfaces/schemas/perception_ground_anomalies.schema.json` and `rover_interfaces/msg/GroundAnomaly.msg`

## Kullanılan Donanım / Yazılım

- Sensor stream: Hardware-independent `/sensors/ground_detector/reading` format (`normalized_signal`, `signal_quality`, `health`, `source_mode`)
- Sensor mount geometry: `base_link` mount offset $x=+0.48\text{ m}$, $y=0.0\text{ m}$, $z=+0.02\text{ m}$ (canonical truth from `config/simulation/sandbox_dimensions.yaml`)
- Data root resolution: Supports `--data-root`, `$IKA_DATA_ROOT/datasets/ground_anomaly_dataset_v0.1/raw`, and repo-local `data/raw` fallback.
- Safety classification: All outputs strictly classified as `classification: "suspected_hazard"`. Non-detections imply `scanned_no_indication`; never outputs or implies "mine", "cleared", or "safe".

## Parametre Seçimi ve Metodoloji Notu

- **$\tau_{\text{signal}} = 0.28$ ($9.3\sigma$ gürültü tabanı üstü) ve $\epsilon = 0.45\text{ m}$:** Yalnız `val` spliti (`scen_val_01–04`) üzerinde seçildi; zayıf inert hedefleri kaçırmadan nominal $\sigma=0.03$ gürültüsünü elemek hedeflendi.
- **$N_{\min} = 4$ (Minimum Küme Örnek Sayısı):** İlk değerlendirmede $N_{\min} = 2$ ile `test` splitinde iki rastgele tekil sıçramanın (false spike) $0.45\text{ m}$ içinde denk gelerek 31 yanlış pozitif oluşturduğu görüldü; gerçek hedefler 10 Hz / 0.27 m/s hızda medyan 17–18 örnek ürettiği için $N_{\min} = 4$'e çıkarıldı. **Metodolojik Not:** $N_{\min} = 4$ `test` splitindeki spike çiftleri gözlemlendikten sonra seçildiği için `test` üzerindeki yanlış pozitif oranı kör (zero-peek) bir ölçüm değil, ayarlanmış (tuned) bir gözlem olarak değerlendirilmelidir.
- **$U_{\min} = 0.20\text{ m}$:** Fiziksel sensör anten ayak izi çözünürlüğünden gelen alt sınır.
- **Önceden Dondurulmuş Eşik Yoktur:** `docs/06_ai_perception/GROUND_ANOMALY_PIPELINE.md` gereği dedektör/fikstür kanıtı öncesinde dondurulmuş bir kabul eşiği yoktur; tablodaki referans hedefler post-hoc gözlem/raporlama amacı taşır.

## Prosedür

1. **Preprocessing Filter (`DeterministicGroundFilter`)**:
   - Quarantines readings where `health != HEALTH_OK (1)` or `signal_quality < 0.50`.
   - Thresholds candidate observations at $\tau_{\text{signal}} = 0.28$.
2. **Spatial-Temporal Clustering (`SpatialTemporalClusterer`)**:
   - Groups projected observations within neighborhood radius $\epsilon = 0.45\text{ m}$ and $N_{\text{min}} = 4$.
   - Signal-weighted centroid: $\mathbf{p}_c = \frac{\sum w_i \mathbf{p}_i}{\sum w_i}$, $w_i = (\max(s_i, 0.001))^2$.
   - 2-sigma spatial uncertainty bound: $U = \max(2 \cdot \sigma_r, 0.20\text{ m})$.
   - *B4 Notu:* B4 aşamasında `ground_clustering.py`, `rover_perception/rfdetr_onnx.py` örneğindeki gibi `rover_perception` altında paylaşılan bir modüle taşınarak offline değerlendirici ile canlı ROS 2 node'unun tek kopyayı kullanması sağlanacaktır.
3. **Ground-Truth Matching (`eval_ground_anomaly_baseline.py`)**:
   - `background_mineralized_pocket` (doğal jeolojik bozulma) hedeflerden ayrılarak **nuisance alarm** (yanlış alarm kaynağı) olarak raporlanır; birincil Recall/Precision yalnız 5 inert hedef sınıfı üzerinde hesaplanır.
   - Ayrıca 6 sınıfın tamamını hedef sayan birleşik metrikler ve operatör ekranında görünen toplam işaret sayısını (mükerrerler dahil) ölçen `operator_screen_precision` ek olarak raporlanır.

Command:
```bash
python ai/eval/eval_ground_anomaly_baseline.py --split all --experiment EXP_GROUND_001
```
*(Veya harici veri köküyle: `python ai/eval/eval_ground_anomaly_baseline.py --data-root "$IKA_DATA_ROOT" --split all`)*

## Sonuç

- **Inert Hedef Recall (Birincil):** **1.0000 on Val** (16/16 inert hedef) and **1.0000 on Test** (38/38 inert hedef). Tüm inert sınıflarda sıfır kaçırma.
- **Inert Hedef Precision (Mineral Cepleri FP Sayılınca):** **0.8000 on Val** (4 nuisance küme + 0 spurious FP) and **0.8636 on Test** (5 nuisance küme + 1 spurious FP). Doğal `background_mineralized_pocket` ceplerinin tamamı (%100 nuisance trigger rate) deterministik eşiği geçti; mineral cepleri ile gerçek inert hedeflerin ayrımı gelecekteki B6/ML aşamasının veya çok-parametreli füzyonun temel iyileştirme alanıdır.
- **Operatör Ekranı İşaret Sayısı (Mükerrerler Dahil):** Val'de 16 inert hedef için **27 işaret** (1.69 işaret/hedef, screen precision 0.5926); Test'te 38 inert hedef için **66 işaret** (1.74 işaret/hedef, screen precision 0.5758).
- **Konum Doğruluğu (Inert CLE):** Val mean **0.1347 m** (p95: **0.2108 m**); Test mean **0.1321 m** (p95: **0.2151 m**).
- **Belirsizlik Kalibrasyonu:** Inert-only değerlendirmede Val **1.0000** (16/16) ve Test **0.9737** (37/38). Tüm 6 sınıf birleşik bakıldığında ise Val **0.9474** (18/19 — nominal $\ge 0.95$ hedefinin hafif altında) ve Test **0.9535** (41/43) ölçülmüştür.
- **Bozulmuş Okuma Reddi:** Test'te **1.0000** (2004/2004). Val splitinde bozulmuş okuma enjekte edilmediği için oran tanımsızdır (**N/A**, 0/0).

## Ölçümler Tablosu (Inert-Only Birincil + Operatör Görünümü)

| Metrik | Val Split (`scen_val_01–04`) | Test Split (`scen_test_01–06`) | Referans Hedefi *(Post-Hoc)* |
| --- | --- | --- | --- |
| Senaryo Sayısı / Taranan Alan | 4 / 576.0 $m^2$ | 6 / 1,350.0 $m^2$ | — |
| İnert Hedef / Mineral Cebi (Nuisance) | 16 inert / 3 cep | 38 inert / 5 cep | — |
| True Positives (Inert) | 16 | 38 | — |
| False Positives (Spurious + Nuisance) | 4 (0 + 4) | 6 (1 + 5) | — |
| False Negatives (Inert) | 0 | 0 | — |
| **Event Recall (Inert)** | **1.0000** | **1.0000** | $\ge 0.90$ |
| **Event Precision (Inert, Nuisance=FP)** | **0.8000** | **0.8636** | — |
| **Event F1 Score (Inert)** | **0.8889** | **0.9268** | — |
| Nuisance Alarm Trigger Rate (Mineral Cebi) | 1.00 (3/3) | 1.00 (5/5) | Düşürülmesi hedef (B6) |
| **Ekrandaki Toplam İşaret / İnert Hedef** | **27 (1.69 / hedef)** | **66 (1.74 / hedef)** | B4/B5 hedefi: $\le 1.10$ |
| **Operator Screen Precision (Mükerrer=Ekstra)** | **0.5926** | **0.5758** | — |
| **CLE Mean / p95 (Inert)** | **0.1347 m / 0.2108 m** | **0.1321 m / 0.2151 m** | $< 0.30\text{ m}$ / $< 0.50\text{ m}$ |
| **Uncertainty Calibration (Inert / Tüm 6 Sınıf)** | **1.0000 / 0.9474** | **0.9737 / 0.9535** | $\ge 0.95$ (Val birleşikte altında) |
| Duplicate Cluster Ratio (Inert / Tüm 6 Sınıf) | 0.4375 / 0.4211 | 0.5789 / 0.5116 | B4/B5 hedefi: $\le 0.10$ |
| Spurious FP Density (Mineral Hariç) | $0.000000 / \text{m}^2$ | $0.000741 / \text{m}^2$ | $< 0.01 / \text{m}^2$ |
| Degraded Rejection Rate | **N/A** (0/0) | **1.0000** (2004/2004) | 100% karantina |

### Geriye Dönük Karşılaştırma (Tüm 6 Tip Hedef Sayıldığında)
- **Val:** TP 19, FP 0, FN 0, Duplicates 8 $\rightarrow$ Precision **1.0000**, Recall **1.0000**, F1 **1.0000**, Screen Precision **0.7037**, Uncertainty Cal **0.9474**.
- **Test:** TP 43, FP 1, FN 0, Duplicates 22 $\rightarrow$ Precision **0.9773**, Recall **1.0000**, F1 **0.9885**, Screen Precision **0.6515**, Uncertainty Cal **0.9535**.

### Hedef Tipine Göre Dağılım (Test Split)

| Tip | Rol | Tespit / Toplam | Oran |
| --- | --- | :---: | :---: |
| `deep_weak_anomaly` | Inert Hedef | 10 / 10 | Recall: **1.00** |
| `inert_metallic_sphere` | Inert Hedef | 7 / 7 | Recall: **1.00** |
| `inert_subsurface_void` | Inert Hedef | 9 / 9 | Recall: **1.00** |
| `inert_metallic_cylinder` | Inert Hedef | 7 / 7 | Recall: **1.00** |
| `shallow_anomaly` | Inert Hedef | 5 / 5 | Recall: **1.00** |
| `background_mineralized_pocket` | Doğal Bozulma (Nuisance) | 5 / 5 | Nuisance Trigger: **1.00** |

## B4/B5 Mükerrer Küme Birleştirme Planı ve Kabul Kriteri

B3 aşamasındaki `SpatialTemporalClusterer` tek geçişli (stateless) Öklid kümeleme ($\epsilon = 0.45\text{ m}$) yaptığı için $0.50\text{ m}$ şerit aralıklı taramalarda komşu şeritler aynı hedef üzerinde iki ayrı küme üretebilmektedir (ekranda 1.74 işaret/hedef).
- **B4/B5 Planı:** Canlı `/perception/ground_anomalies` ROS 2 düğümünde (`rover_perception`) `map` çerçevesinde durumlu (stateful) bir anomali kayıt defteri tutulacak; mevcut bir kümenin belirsizlik/şerit yarıçapı içine düşen yeni gözlemler yeni `anomaly_id` açmak yerine mevcut kümeyi güncelleyecektir.
- **B5 Kabul Kriteri:** Gazebo canlı testinde `duplicate_cluster_ratio <= 0.10` ($\le 1.10$ işaret/hedef) sağlanması hedeflenmektedir.

## Limitations / Threats to Validity

- **Simulated Synthetic Fixture:** Evaluations are conducted on `ground_anomaly_dataset_v0.1` synthesized under Gazebo R3 detector dynamics.
- **Parameter Peeking Note:** $N_{\min} = 4$ was adjusted after observing spike pairs on `test`; `test` precision should be treated as a tuned observation.
- **Mineral Pocket Nuisance Alarms:** A single scalar threshold cannot separate `background_mineralized_pocket` (amplitude ~0.35–0.40) from `deep_weak_anomaly` (~0.50–0.55) without risking false negatives on deep targets.
- **Physical Sensor Absence:** Physical platform is in `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION` mode; physical ground detector model and hardware are not yet accepted.
- **Keep-Out Authority:** Detections output strictly `classification: "suspected_hazard"`. The anomaly pipeline never commands wheel actuators or declares an area "safe" or "cleared".
