# EXP_COLOR_001 — R15: renkli 3B çıktı kanonik simülasyon açılışında

## Deney Başlığı

MVP R15 ilk dilimi: İlker'in ön kamera RGB-LiDAR renklendirme düğümü (`rover_perception` `colorizer_node.py`, MVP I6) tek komutluk simülasyona girer: `sim.launch.py colorized_points:=true`. Bu deney entegrasyonu ölçer: sözleşme, zaman, görüş alanı, bilinen bir nesnenin `map` geometrisi ve rengi. Renklendirme matematiği EXP_FUSION_001–004'te ölçüldü (İlker).

## Hipotez

Eşikler `rover_bringup/test/test_sim_colorized_points.py`'de koşudan önce sabitlendi (2026-11-23):

1. `/perception/lidar/colorized_points` tek yayıncı `perception_colorizer`; tip `sensor_msgs/msg/PointCloud2`; BEST_EFFORT (`sensor_stream`).
2. Durma evresinde ≥ 10, dönüş evresinde ≥ 2 bulut. Hepsi `map`, alanlar `x, y, z, rgb` (float32; 0/4/8/12), `point_step` 16, bulut başına ≥ 1000 nokta.
3. Renkli bulut damgalarının ≥ %95'i alınan bir `/sensors/lidar/points` damgasına eşit (tarama zamanı korunur).
4. Araç dururken noktaların ≥ %99'u kamera konumundan ±47° yatay görüşte (90° HFOV + pay).
5. `obstacle_box_large` (dünya (6, 2), 1 × 1 × 1 m; harita = dünya, araç orijinde doğar): kutu merkezine 1.5 m'den yakın ve `map` z 0.1–0.7 m arası noktalar her evrede (durma; 0.3 rad/s ile ~25° sola ve geri dönüş) ≥ 50. Bunların ≥ %90'ı kutu sınırının 0.15 m içinde (yanlış zaman/TF kutuyu döndükçe yayar).
6. Kutu üstündeki noktaların ≥ %80'inde kırmızı > mavi + 10 (malzeme 0.6 / 0.3 / 0.2).
7. Kapanışta çöken süreç yok. Ayrıca RTF ve nokta sayısı yazılır (eşik yok).

## Ortam

Gazebo

- Experiment ID: EXP_COLOR_001
- Tarih/saat: 2026-11-23
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas; renklendirme düğümünün sahibi Mustafa İlker Çınar
- Git commit / branch: `feature/r15-colorized-bringup`
- Container image / config: `ika-r8` konteyneri (`ika-dev-sim`; `cv_bridge` ve OpenCV 4.5.4 içinde, `onnxruntime` yok ve gerekmez); `rover_perception/config/colorizer_node.yaml` değişmedi
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition, `navigation:=false` (doğrudan `/cmd_vel`)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (3/3, 2026-11-23, `feature/r15-colorized-bringup`; eşikler değişmedi).

### Deneme 1 — geçmedi (r15c1, entegrasyon kusuru)

`perception_colorizer` açılışta düştü: `ModuleNotFoundError: No module named 'rover_perception'`. Neden: `rover_perception` Python modülünü düğüm betiğinin yanına kurar ve betiğin kendi dizinine güvenir; ekibin belgelenmiş derlemesi `colcon build --symlink-install` ile kurulu betik `src/rover_perception/scripts/` altındaki dosyaya sembolik bağdır, Python betik dizinini bağı çözerek `scripts/` alır ve modülü bulamaz. Paketin birim testleri modülü kaynak ağacından içe aktardığı için bunu göremiyordu; düğümü kanonik simde ilk kez başlatan bu deney gördü.

Revizyon (Rover Core tarafı, `sim.launch.py`): renklendirici dahil etmesi kapsamlı bir `GroupAction` içinde, `PYTHONPATH`'in başına yalnız bu dahil etme için `<rover_perception kurulumu>/lib/rover_perception` eklenir (diğer düğümler etkilenmez). Kalıcı düzeltme paketin kendisinde (İlker'e devir, `_shared/HANDOFF.md`). Eşikler değişmedi; deneme 2 = r15d1–3.

### Deneme 2 — **PASSED (3/3)**

| Tekrar | Bulut (durma / dönüş) | Bulut başına nokta (en az / ortanca) | Damga eşleşmesi | Görüşte (durma) | Kutu: yakın / kutu üstünde / kahverengi (durma) | Kutu (dönüş) | RTF |
|---|---|---|---|---|---|---|---|
| r15d1 | 155 / 24 | 27 997 / 31 599 | 1.000 | 1.0000 | 95 635 / 1.000 / 1.000 | 61 256 / 1.000 / 0.996 | 0.31 |
| r15d2 | 152 / 25 | 28 000 / 31 600 | 1.000 | 1.0000 | 93 829 / 1.000 / 1.000 | 61 531 / 1.000 / 0.996 | 0.31 |
| r15d3 | 154 / 24 | 28 037 / 31 601 | 1.000 | 1.0000 | 95 036 / 1.000 / 1.000 | 52 119 / 1.000 / 0.996 | 0.31 |

- Tek yayıncı `perception_colorizer`, `sensor_msgs/msg/PointCloud2`, BEST_EFFORT; frame `map`; alanlar `x, y, z, rgb` float32 0/4/8/12, `point_step` 16.
- Kutu noktalarının ortanca rengi (95, 68, 55): kutu malzemesiyle uyumlu kahverengi (ışık altında). Dönüş sırasında kutu noktaları sınırın 0.15 m içinde kaldı (zaman/TF hatası olsa kutu dönüşle yayılırdı).
- Kapanış denetimi temiz. RTF 0.31 (renklendirici açıkken; kapalı headless ~0.35, ölçülmüş karşılaştırma değil).
- Açık: renklendirici yalnız ön kameranın görüş alanını renkler (tasarım gereği; görüş dışı noktalar yayınlanmaz). Tespit düğümü (`detections.launch.py`) bu argümana dahil değil: ONNX çalışma ortamı ve model dağıtımı Oğuzhan'ın kararı (`workspaces/ai_perception/HANDOFF.md`).

- Tekrar (2026-11-24, `PYTHONPATH` eklemesi kaldırıldıktan sonra, İlker'in içe aktarma düzeltmesiyle): renklendirici `--symlink-install` ile 3/3 açıldı. Bir koşuda kutu ölçütü 0.867 (sınır 0.90). Neden GLIM açılışındaki harita yön hatası (−0.032 rad × ~6 m), renklendirici değil. EXP_SLAM_004 `NAIVE` açılışla 6/6 1.000. Test o tarihten beri duruştaki harita yön hatasını ayrıca denetliyor (≤ 0.005 rad, C0).


- Simülasyon TF'i ve kamera iç parametreleri; kalibrasyon iddiası değildir.
