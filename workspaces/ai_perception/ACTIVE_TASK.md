# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-11-04
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-DETNODE-001 (MVP I4)
- Branch: `feature/ai-i4-detections-node` (PR #12 `feature/ai-i3-onnx` üzerine kurulu)
- Amaç: `/perception/detections` ROS 2 node (ONNX RF-DETR-N), registry'den topic/QoS/frame, Gateway için salt-okunur sürüm parametreleri.
- Ortak bileşen: `ros2_ws/src/rover_perception` (paket yapısı bu görevde sahiplenildi).
- Planlanan dosyalar: `ros2_ws/src/rover_perception/{CMakeLists.txt,package.xml,README.md,rover_perception/*,scripts/detection_node.py,launch/*,config/*,test/*}`, `ai/eval/eval_rfdetr_onnx.py` (ortak modüle geçiş), AI workspace kayıtları (Hat I + HANDOFF), `people/mustafa_ilker_cinar/{AI_WORKLOG,MVP_PLAN}.md`.
- Mevcut kontrol noktası: I4 tamamlandı; teslim `develop`a PR ile (#12'den sonra).
- Son doğrulama: 2026-11-04 `colcon build/test` (6 test, 0 hata); `ros2 launch` + replay; EXP_AI_004 refactor kontrolü byte-identical.
- Sonraki adım: PR #12 ve bu PR merge; ardından I5 Gazebo kamera canlı testi.
- Çakışma kontrolü: 2026-11-04 tarandı; `rover_perception` başka aktif görevde sahiplenilmemiş; Baran PR #11/#13 yalnız `ai/datasets/ground_anomaly_*` ve Hat B.

Önceki görevler: `AI-ONNX-001` (I3) PR #12 (açık). `AI-BASELINE-001` (I2) PR #5/#6/#7. `AI-DATASET-001` (I1) PR #4 `3357ad8`. `AI-ENV-001` PR #1 `7a9beeb`. Ayrıntı `WORKLOG.md`.

## Hat B — Baran Azabağaoğlu (zemin anomalisi)

Status: IDLE

- Son güncelleme: 2026-10-21
- Görev sahibi: None (Baran'ın iş bölümü onayı bekleniyor; `HANDOFF.md`)
- Çalışan AI/kişi: None
- Görev kimliği: None (önerilen ilk görev: B1 `ground_anomaly_dataset_v0.1` spesifikasyonu)
- Planlanan dosyalar: None
- Sonraki adım: Baran iş bölümünü onaylar ve `feature/ai-ground-anomaly-*` branch'inde B1'i açar.
