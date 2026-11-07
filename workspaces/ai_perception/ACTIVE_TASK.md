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
