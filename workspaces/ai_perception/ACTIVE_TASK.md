# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-11-07
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-LEARN-001 (İlker için öğrenme rehberi + Gazebo algılama demosu araçları); önceki: AI-COLORIZE-001 (MVP I6, PR #21)
- Branch: `feature/ai-learning-guide` (PR #21 `feature/ai-i6-colorized-points` üzerine kurulu)
- Amaç: `/perception/lidar/colorized_points` üretici node'u (yalnız renkli noktalar `x,y,z,rgb`), açık geçersiz-girdi politikası ve simülasyon ölçümleri.
- Ortak bileşen: `ros2_ws/src/rover_perception` (Hat I). Simülasyon paketleri yalnız çalıştırıldı.
- Planlanan dosyalar: `ros2_ws/src/rover_perception/{CMakeLists.txt,package.xml,README.md,config/colorizer_node.yaml,launch/colorized_points.launch.py,rover_perception/colorize.py,scripts/colorizer_node.py,test/test_colorize.py,test/test_colorizer_node.py,test/test_detection_node.py}`, `ai/eval/eval_colorization.py`, `ai/experiments/EXP_FUSION_001/`, AI workspace kayıtları (Hat I + HANDOFF), `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Mevcut kontrol noktası: I6 DONE (PR #21 açık); öğrenme rehberi ve demo araçları (`ai/tools/`, `rover_perception/rviz/perception_demo.rviz`) hazır, teslim PR ile (#21'den sonra).
- Son doğrulama: 2026-11-07 `colcon test` 29 test (tekrarlı koşular 0 hata; taze konteynerde bir kez 2 hata, tekrarlanamadı), Gazebo canlı (~10 dk), EXP_FUSION_001.
- Sonraki adım: PR merge; Zeynep/Oğuzhan alan düzeni yanıtı; sonraki plan İlker ile.
- Çakışma kontrolü: 2026-11-07; `rover_perception` başka aktif görevde yok.

Önceki görevler: `AI-DEPLOY-001` (I9) PR #20 `930d6e1`. `AI-FINETUNE-002` (I8) PR #18 `320c102`. `AI-DATASET-002` (I5) PR #17 `e37a442`. `AI-OPPOINT-001` PR #16 `b956634`. `AI-SIMLIVE-001` PR #15 `92dfec5`. `AI-DETNODE-001` (I4) PR #14 `329fd6a`. `AI-ONNX-001` (I3) PR #12 `3160473`. `AI-BASELINE-001` (I2) PR #5/#6/#7. `AI-DATASET-001` (I1) PR #4 `3357ad8`. `AI-ENV-001` PR #1 `7a9beeb`. Ayrıntı `WORKLOG.md`.

## Hat B — Baran Azabağaoğlu (zemin anomalisi)

Status: ACTIVE

- Son güncelleme: 2026-11-04
- Görev sahibi: Baran Azabağaoğlu
- Çalışan AI/kişi: ekip, Baran'ın talebi ve onayıyla
- Görev kimliği: AI-GROUND-001 (MVP B1)
- Branch: `feature/ai-ground-anomaly-dataset`
- Amaç: `ground_anomaly_dataset_v0.1` spesifikasyonu, veri şeması, validatör ve seed'li offline fixture üreteci ve metrik çerçevesi.
- Ortak bileşen: Yok (bu görev yalnız zemin anomalisi veri kümesi ve doğrulama araçlarını kapsar).
- Planlanan dosyalar: `ai/datasets/ground_anomaly_dataset_v0.1/*`, `ai/datasets/tools/build_ground_anomaly_dataset.py`, `ai/datasets/tools/validate_ground_dataset.py`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,HANDOFF}.md`, `people/baran_azabagaoglu/AI_WORKLOG.md`.
- Mevcut kontrol noktası: B1 tamamlandı; İlker'in PR #11 review düzeltmeleri (`3af2988`) incelendi, test edildi, `feature/ai-ground-anomaly-dataset` dalına merge edilip GitHub'a pushlandı. PR #11 `develop` merge'e hazır.
- Son doğrulama: `validate_ground_dataset.py` (22 senaryo, 225.726 okuma, 98 hedef) ve `validate_repository.py` tam geçti.
- Sonraki adım: PR #11'in `develop`a merge edilmesi; ardından B2/B3 filtreleme ve kümeleme baseline'ı (`EXP_GROUND_001`).
- Çakışma kontrolü: Diğer aktif görevlerle çakışan dosya bulunmamaktadır.
