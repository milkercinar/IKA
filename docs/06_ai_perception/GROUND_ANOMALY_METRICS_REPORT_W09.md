# Hat B — Zemin Anomalisi Metrik Raporu (W09 / W10)

- **Tarih:** 2026-12-20
- **Sahip:** Baran Azabağaoğlu (AI / Perception — Hat B)
- **Çalışma Modu:** `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION` (fiziksel zemin dedektörü henüz seçilmemiş/teslim alınmamıştır; tüm ölçümler sentetik offline veri kümesi ve birim/sözleşme testleri üzerindedir)
- **Kapsam:** `ground_anomaly_dataset_v0.1`, `EXP_GROUND_001` (B3), `EXP_GROUND_002` (çoklu şerit birleştirme), `EXP_GROUND_003` (B6 hafif ML sınıflandırıcısı), `rover_ground_anomaly` ROS 2 paketi (B4), dedektör olayı ile görsel gözlem ayrımı (W07) ve açık kalan fiziksel/simülasyon kalemleri (W10).

---

## 1. Veri Kümesi ve Yazılım Sürümleri

| Bileşen | Sürüm / Yol | Not |
| --- | --- | --- |
| Veri Kümesi | `ground_anomaly_dataset_v0.1` (`ai/datasets/ground_anomaly_dataset_v0.1/`) | 22 ayrık tarama senaryosu (12 train, 4 val, 6 test), 225.726 gözlem, 98 hedef (82 inert + 16 mineral cebi), SHA-256 doğrulamalı; R3 Gazebo hata modeli uyumlu (PR #11 `90ec6a8`) |
| Paylaşılan Çekirdek & ROS 2 Paketi | `rover_ground_anomaly` (`ros2_ws/src/rover_ground_anomaly/`) | `rover_perception`'dan bağımsız `ament_cmake` paketi; `/sensors/ground_detector/reading` → `/perception/ground_anomalies` (`frame: map`, `spin_thread=True` + gecikmeli TF kuyruğu) (PR #47) |
| B6 Sınıflandırıcı Modeli | `b6_logreg_v0.1` (`ai/experiments/EXP_GROUND_003/model_b6_logreg_v0.1.json`) | Saf NumPy L2 lojistik regresyon, 6 yorumlanabilir özellik, 1 KB JSON, sıfır harici ML bağımlılığı (PR #80) |
| Sözleşme Uyumu | ROS 1.4.0 / MQTT 1.1.0–1.2.0 / Schema 1.0.0 | `GroundDetectorReading.msg`, `GroundAnomalyArray.msg`, `perception_ground_anomalies.schema.json` |

---

## 2. Deney Sonuçları Özeti (`EXP_GROUND_001 → 002 → 003`)

Aşağıdaki tüm sayılar kendi deney klasörlerindeki JSON çıktılarından alınmıştır (`ai/experiments/EXP_GROUND_00{1,2,3}/`). Birincil değerlendirmede doğal jeolojik bozulma (`background_mineralized_pocket`) hedef sayılmaz, **nuisance alarm (FP)** olarak değerlendirilir.

### Test Split Karşılaştırması (6 Senaryo, 38 İnert Hedef, 5 Mineral Cebi, 1.350 m²)

| Metrik | `EXP_GROUND_001` (B3 Baseline) | `EXP_GROUND_002` (+ Şerit Birleştirme) | `EXP_GROUND_003` (+ B6 ML) | Not / Metodoloji |
| --- | :---: | :---: | :---: | --- |
| **Inert Event Precision** | `0.8636` | `0.8780` | **`0.9231`** | Mineral cepleri FP sayılır |
| **Inert Event Recall** | `1.0000` (38/38) | `0.9474` (36/38) | **`0.9474`** (36/38) | B6 sıfır ek recall kaybı; 2 yakın çift (`<0.55 m`) tek keep-out'ta birleşti |
| **Inert Event F1 Score** | `0.9268` | `0.9114` | **`0.9351`** | Serideki en yüksek F1 |
| **Operator Screen Precision** | `0.5758` | `0.8780` | **`0.9231`** | Mükerrerler ve nuisance dahil (+34.7 puan vs B3) |
| **Ekrandaki İşaret / İnert Hedef** | `66` (`1.74`) | `41` (`1.08`) | **`39` (`1.03`)** | Hedef $\le 1.10$ karşılandı |
| **Duplicate Cluster Ratio (Inert)** | `0.5789` | **`0.0000`** | **`0.0000`** | Ön-kayıtlı hedef $\le 0.10$ karşılandı |
| **Nuisance Trigger Rate (Mineral)** | `1.00` (5/5) | `0.80` (4/5) | **`0.60`** (3/5) | Val splitinde `0.00` (0/3) |
| **CLE Ortalama / p95 (Inert)** | `13.2 / 21.5 cm` | **`7.5 / 18.1 cm`** | **`7.5 / 18.1 cm`** | Komşu şerit birleştirmeyle %43 hata azalması |
| **Uncertainty Calibration (Inert)** | `0.9737` | **`1.0000`** | **`1.0000`** | 2-sigma kapsama ($\ge 0.95$ karşılandı) |
| **Degraded Rejection Rate** | `1.0000` (2004/2004) | `1.0000` (2004/2004) | `1.0000` (2004/2004) | Bozuk/hatalı okumalar %100 karantinada (Val: `N/A`, 0/0) |

### Validation Split Özeti (4 Senaryo, 16 İnert Hedef, 3 Mineral Cebi, 576 m²)

| Deney | Inert Precision | Inert Recall | Inert F1 | Screen Prec | Duplicate Ratio | Nuisance Rate | CLE Mean |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `EXP_GROUND_001` | `0.8000` | `1.0000` (16/16) | `0.8889` | `0.5926` | `0.4375` | `1.00` (3/3) | `13.5 cm` |
| `EXP_GROUND_002` | `0.8333` | `0.9375` (15/16) | `0.8824` | `0.8333` | `0.0000` | `1.00` (3/3) | `9.0 cm` |
| `EXP_GROUND_003` | **`1.0000`** | `0.8750` (14/16) | **`0.9333`** | **`1.0000`** | `0.0000` | **`0.00`** (0/3) | `9.5 cm` |

---

## 3. Dedektör Olayı ile Görsel Gözlem Ayrımı (W07 Kuralı)

Proje mimarisi gereği görsel algılama (Hat I) ile zemin anomalisi algılaması (Hat B) birbirinden kesin olarak ayrılır:

| Özellik | Hat I — Görsel Algılama | Hat B — Zemin Anomalisi |
| --- | --- | --- |
| **Girdi Sensörü** | Ön RGB kamera (`/sensors/camera/front/image_raw`) | Zemin dedektörü (`/sensors/ground_detector/reading`) |
| **Çıktı Topic & Mesaj** | `/perception/detections` (`vision_msgs/Detection2DArray`) | `/perception/ground_anomalies` (`rover_interfaces/GroundAnomalyArray`) |
| **Çerçeve (Frame)** | `camera_front_optical_frame` | `map` (TF2 `map <- ground_detector_link` ile) |
| **Paket** | `rover_perception` (`ika-dev-ai` / `sim`) | `rover_ground_anomaly` (`sim` / `ros`) |
| **Semantik** | Görsel sınıf etiketi (`person`, `car`, `truck`, `backpack`) | Yalnız `suspected_hazard` (asla onaylı mayın değil) |
| **Otonomi Etkisi** | Gözlem/raporlama; keep-out üretmez | `rover_hazard` keep-out + Nav2 otonom yeniden planlama |

**Güvenlik Sözleşmesi:**
- Zemin dedektöründen sinyal gelmemesi veya rover'ın bölgeden geçmesi **asla "güvenli" veya "temizlenmiş" (`safe`/`cleared`) kanıtı değildir**; geçerli sinyalsiz hücreler yalnız `scanned_no_indication` olarak işaretlenir.
- B6 ML sınıflandırıcısı düşük öncelikli nuisance kümelerini ham kayıtlardan **silmez** ve motor/keep-out politikasını atlayamaz.

---

## 4. Gösterilenler, Gösterilmeyenler ve Ocak Donanım Eksikleri (W10)

### Doğrulananlar
- `ground_anomaly_dataset_v0.1` SHA-256 bütünlüğü ve ayrık split doğrulaması (`validate_ground_dataset.py`).
- `EXP_GROUND_001` (baseline), `EXP_GROUND_002` (sıfır test sızıntılı şerit birleştirme) ve `EXP_GROUND_003` (sıfır test sızıntılı B6 ML sınıflandırıcı) tekrarlanabilir offline ölçümleri.
- `rover_ground_anomaly` birim testleri (`test_ground_clustering.py`: 5/5) ve repository/schema doğrulayıcıları.

### Henüz Gösterilmeyenler / Açık Kalemler
- **B5 Canlı Gazebo R3/R14 Entegrasyonu:** `rover_ground_anomaly` (`PR #47`, `PR #79`, `PR #80`) için Jammy/Humble konteynerinde `test_ground_anomaly_node_delayed_tf` ve `anomaly_baseline:=false` ile canlı Gazebo + R14 keep-out koşusu tamamlanacak.
- **Fiziksel Zemin Dedektörü (Ocak Kapısı — TBD):** Fiziksel dedektör modeli, montaj yüksekliği, EMI/toprak gürültü profili ve gerçek inert bench verisi henüz mevcut değildir. Donanım geldiğinde `ground_clustering` eşikleri ve `model_b6_logreg_v0.1.json` ağırlıkları gerçek bench verisiyle yeniden kalibre edilecektir.
