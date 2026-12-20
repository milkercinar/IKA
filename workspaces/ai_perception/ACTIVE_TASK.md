# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-12-03
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-PLATFORM-001 (Oğuzhan isteği: AI konteyneri host ağı + algılama sim/real anahtarları)
- Branch: `feature/ai-host-network-and-profiles`
- Amaç: Görsel hattın bütün EXP_AI/EXP_FUSION sonuçlarını tek raporda ve sunum tablosunda toplamak; sürüm adayı ve W08 ölçümü gelince tamamlamak.
- Ortak bileşen: `docker/docker-compose.yml` (Rover Core; Oğuzhan'ın isteğiyle, PR'da onun incelemesine).
- Planlanan dosyalar: `ai/tools/{ground_station_sample.py,export_ground_station_sample.py,record_ground_station_sample.sh,validate_ground_station_sample.py,test_ground_station_sample.py}`, `ai/samples/ground_station_v0.1/`, AI workspace kayıtları (Hat I + HANDOFF), `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Mevcut kontrol noktası: host ağı uygulandı ve konteyner yolunda doğrulandı; anahtar listesi yazıldı. W10 (I19) 31 Aralık.
- Son doğrulama: 2026-11-25 paket validator'ı, 4 birim testi, repository validator'ları.
- Sonraki adım: Oğuzhan native doğrulaması ve P1 iskeleti; sonra AI değerlerini taşımak ve TBD kapısı.
- Çakışma kontrolü: 2026-11-25; dosyalar Hat I'e ait.

Önceki görevler: `AI-R11MAP-001` (I16) PR #36. `AI-BRINGUP-001` PR #35. `AI-TURNING-001` (I15) PR #32 `34228ab`. `AI-MOTION-001` (I14) PR #31 `06ab6b1`. `AI-MODELDIST-001` (I13) PR #30 `8e36c84`. `AI-PROBE-001` PR #29 `5abb319`. `AI-GSSAMPLE-001` (I11) PR #28 `ea1ff68`. `AI-LOCALIZE-001` (I10) PR #27 `3ef0e99`. `AI-LEARN-001` PR #22. `AI-COLORIZE-001` (I6) PR #21 `2c75c33`. `AI-DEPLOY-001` (I9) PR #20 `930d6e1`. `AI-FINETUNE-002` (I8) PR #18 `320c102`. `AI-DATASET-002` (I5) PR #17 `e37a442`. `AI-OPPOINT-001` PR #16 `b956634`. `AI-SIMLIVE-001` PR #15 `92dfec5`. `AI-DETNODE-001` (I4) PR #14 `329fd6a`. `AI-ONNX-001` (I3) PR #12 `3160473`. `AI-BASELINE-001` (I2) PR #5/#6/#7. `AI-DATASET-001` (I1) PR #4 `3357ad8`. `AI-ENV-001` PR #1 `7a9beeb`. Ayrıntı `WORKLOG.md`.

## Hat B — Baran Azabağaoğlu (zemin anomalisi)

Status: ACTIVE

- Son güncelleme: 2026-12-20
- Görev sahibi: Baran Azabağaoğlu
- Çalışan AI/kişi: ekip, Baran'ın talebi ve onayıyla
- Görev kimliği: AI-GROUND-005 (MVP B6 — Hafif ML Mineral Cebi Sınıflandırıcısı, `EXP_GROUND_003`)
- Branch: `feature/ai-ground-anomaly-b6-classifier` (PR #79 `feature/ai-ground-anomaly-consolidation` üzerine)
- Amaç: `background_mineralized_pocket` (nuisance) kümelerini gerçek inert hedeflerden ayıran saf NumPy L2 lojistik regresyon sınıflandırıcısı (`ground_classifier.py`) geliştirip sıfır test sızıntısıyla (`EXP_GROUND_003`) ölçmek.
- Ortak bileşen: Yok (yalnız `rover_ground_anomaly`, `ai/eval/` ve `ai/experiments/EXP_GROUND_003/`).
- Planlanan dosyalar: `ros2_ws/src/rover_ground_anomaly/rover_ground_anomaly/ground_classifier.py`, `ros2_ws/src/rover_ground_anomaly/test/test_ground_clustering.py`, `ai/eval/eval_ground_classifier_b6.py`, `ai/experiments/EXP_GROUND_003/*`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `people/baran_azabagaoglu/AI_WORKLOG.md`.
- Mevcut kontrol noktası: `EXP_GROUND_003` tamamlandı (Test: Inert Precision `0.8780 → 0.9231`, Inert F1 `0.9114 → 0.9351`, Screen Precision `0.9231`, Recall `0.9474` korundu, Nuisance Rate `0.80 → 0.60`, Val Nuisance `0/3`); PR açılmaya hazır.
- Son doğrulama: 2026-12-20 `test_ground_clustering.py` (5/5), `EXP_GROUND_003`, `validate_repository.py`, `validate_person_history.py`, `validate_hardware_state.py` tam geçti.
- Sonraki adım: PR #47 → PR #79 → B6 PR merge sırası; ardından B5 canlı Gazebo testi ve W09/W10 Hat B özet raporu.
- Çakışma kontrolü: PR #79 üzerine kurulu; `rover_perception` dokunulmamış.
