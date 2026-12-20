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

- Son güncelleme: 2026-12-08
- Görev sahibi: Baran Azabağaoğlu
- Çalışan AI/kişi: ekip, Baran'ın talebi ve onayıyla
- Görev kimliği: AI-GROUND-003 (MVP B4)
- Branch: `feature/ai-ground-anomaly-node`
- Amaç: Ayrı `rover_ground_anomaly` paketi içinde paylaşılan `ground_clustering` modülü, `/sensors/ground_detector/reading` → `/perception/ground_anomalies` ROS 2 düğümü (`ground_anomaly_node.py`), TF kuyruk/thread düzeltmesi, launch/config ve sözleşme testleri.
- Ortak bileşen: Yok (`rover_perception` paketine dokunulmadı; yeni `rover_ground_anomaly` paketi ayrıldı).
- Planlanan dosyalar: `ros2_ws/src/rover_ground_anomaly/*`, `ai/eval/ground_clustering.py`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md`, `people/baran_azabagaoglu/AI_WORKLOG.md`.
- Mevcut kontrol noktası: İlker'in PR #47 review maddeleri (1: ayrı `rover_ground_anomaly` paketi, 2: `spin_thread=True` + gecikmeli TF kuyruğu ve testi, 3: `origin/develop` senkronizasyonu) tamamlandı; yeniden incelemeye hazır.
- Son doğrulama: 2026-12-08 `test_ground_clustering.py` (3/3), `py_compile`, `eval_ground_anomaly_baseline.py --split val`, `validate_repository.py`, `validate_person_history.py`, `validate_hardware_state.py` tam geçti; ROS 2 Humble/Gazebo canlı doğrulaması konteynerde tekrarlanacak.
- Sonraki adım: PR #47'nin İlker tarafından canlı Gazebo'da tekrar denenip onaylanması ve `develop`a merge edilmesi; ardından B5.
- Çakışma kontrolü: `origin/develop` (`b497d03`) ile senkronize; `rover_perception` dokunulmamış.
