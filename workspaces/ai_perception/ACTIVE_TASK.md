# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-11-04
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-DATASET-002 (MVP I5 ikinci dilim: `dataset_v0.2` + `EXP_AI_007`)
- Branch: `feature/ai-i5-dataset-v0.2` (PR #16 `feature/ai-operating-point` üzerine kurulu)
- Amaç: Gazebo'da rover ön kamera bakışından render edilen, Gazebo kutularıyla etiketli `dataset_v0.2` (aynı 4 sınıf; test yalnız görülmemiş modeller) ve mevcut modelin bu veride ölçümü.
- Ortak bileşen: None. Kanonik dünya (`rover_simulation`) yalnız okunur, değiştirilmez.
- Planlanan dosyalar: `ai/datasets/dataset_v0.2/`, `ai/datasets/tools/build_sim_dataset.py`, `ai/experiments/EXP_AI_007/`, AI workspace kayıtları (Hat I), `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Mevcut kontrol noktası: dataset üretildi ve doğrulandı; EXP_AI_007 tamamlandı; teslim `develop`a PR ile (#16'dan sonra).
- Son doğrulama: 2026-11-04 `validate_dataset.py dataset_v0.2 --with-data --check-images` (1503 checksum); EXP_AI_007 val/test.
- Sonraki adım: PR merge; ardından I6 RGB–LiDAR renklendirme (Oğuzhan ile) ve İlker onayıyla v0.2 fine-tune kararı.
- Çakışma kontrolü: 2026-11-04; yeni dosyalar Hat I'e ait; Baran PR #11 yalnız `ground_anomaly_*`.

Önceki görevler: `AI-OPPOINT-001` PR #16 (açık). `AI-SIMLIVE-001` (I5 ilk dilim) PR #15 `92dfec5`. `AI-DETNODE-001` (I4) PR #14 `329fd6a`. `AI-ONNX-001` (I3) PR #12 `3160473`. `AI-BASELINE-001` (I2) PR #5/#6/#7. `AI-DATASET-001` (I1) PR #4 `3357ad8`. `AI-ENV-001` PR #1 `7a9beeb`. Ayrıntı `WORKLOG.md`.

## Hat B — Baran Azabağaoğlu (zemin anomalisi)

Status: ACTIVE

- Son güncelleme: 2026-11-07
- Görev sahibi: Baran Azabağaoğlu
- Çalışan AI/kişi: ekip, Baran'ın talebi ve onayıyla
- Görev kimliği: AI-GROUND-002 (MVP B3)
- Branch: `feature/ai-ground-anomaly-baseline`
- Amaç: Deterministik zemin anomalisi filtreleme ve uzamsal-zamansal kümeleme baseline algoritması ve değerlendirme çerçevesi (`EXP_GROUND_001`).
- Ortak bileşen: Yok (bu görev yalnız Hat B zemin anomalisi filtreleme/kümeleme algoritması ve deney çıktısını kapsar).
- Planlanan dosyalar: `ai/eval/ground_clustering.py`, `ai/eval/eval_ground_anomaly_baseline.py`, `ai/experiments/EXP_GROUND_001/*`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,WORKLOG}.md`, `people/baran_azabagaoglu/AI_WORKLOG.md`.
- Mevcut kontrol noktası: Algoritma geliştirme ve EXP_GROUND_001 benchmark'ı başlatıldı.
- Son doğrulama: PR #11 develop merge sonrası temiz başlangıç; repository ve schema doğrulayıcıları passed.
- Sonraki adım: Filtreleme ve kümeleme modülü kodlaması, val ve test splitleri üzerinde benchmark değerlendirmesi, metriklerin ve deney raporunun üretilmesi.
- Çakışma kontrolü: Hat I (`feature/ai-i5-dataset-v0.2`) ile bağımsız; dosya çakışması yok.
