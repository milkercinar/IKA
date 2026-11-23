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

Koşulmadı (R9 Gazebo zinciri bitince).

- Simülasyon TF'i ve kamera iç parametreleri; kalibrasyon iddiası değildir.
