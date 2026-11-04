# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-11-04
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-SIMLIVE-001 (MVP I5, ilk dilim: Gazebo canlı test + bayat kare politikası; `dataset_v0.2` ayrı görev)
- Branch: `feature/ai-i5-gazebo-live`
- Amaç: `/perception/detections` node'unu Gazebo ön kamerasıyla canlı çalıştırmak; kamera hızı > çıkarım hızı iken kuyruktaki eski kareleri işlememek (en yeni kare).
- Ortak bileşen: `ros2_ws/src/rover_perception` (Hat I). Simülasyon paketleri yalnız okunur/çalıştırılır, değiştirilmez (Oğuzhan).
- Planlanan dosyalar: `ros2_ws/src/rover_perception/{CMakeLists.txt,README.md,rover_perception/latest_frame.py,scripts/detection_node.py,test/test_latest_frame.py}`, `ai/experiments/EXP_AI_005/`, AI workspace kayıtları (Hat I), `people/mustafa_ilker_cinar/{AI_WORKLOG,MVP_PLAN}.md`.
- Mevcut kontrol noktası: I5 ilk dilim tamamlandı (`EXP_AI_005`); teslim `develop`a PR ile.
- Son doğrulama: 2026-11-04 `colcon build/test rover_perception` (10 test, 0 hata, 0 atlanan); Gazebo canlı 60 s + Ctrl+C temiz kapanış; 15 Hz replay I4/I5 karşılaştırması.
- Sonraki adım: PR merge; ardından I5 ikinci dilim `dataset_v0.2` (yeni görev).
- Çakışma kontrolü: 2026-11-04 tarandı; `rover_perception` başka aktif görevde sahiplenilmemiş; contract 1.4.0 kamera/detections girdilerini değiştirmiyor.

Önceki görevler: `AI-DETNODE-001` (I4) PR #14 `329fd6a`. `AI-ONNX-001` (I3) PR #12 `3160473`. `AI-BASELINE-001` (I2) PR #5/#6/#7. `AI-DATASET-001` (I1) PR #4 `3357ad8`. `AI-ENV-001` PR #1 `7a9beeb`. Ayrıntı `WORKLOG.md`.

## Hat B — Baran Azabağaoğlu (zemin anomalisi)

Status: IDLE

- Son güncelleme: 2026-10-21
- Görev sahibi: None (Baran'ın iş bölümü onayı bekleniyor; `HANDOFF.md`)
- Çalışan AI/kişi: None
- Görev kimliği: None (önerilen ilk görev: B1 `ground_anomaly_dataset_v0.1` spesifikasyonu)
- Planlanan dosyalar: None
- Sonraki adım: Baran iş bölümünü onaylar ve `feature/ai-ground-anomaly-*` branch'inde B1'i açar.
