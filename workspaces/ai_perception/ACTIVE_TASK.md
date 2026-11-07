# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-11-07
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-FINETUNE-002 (MVP I8: `dataset_v0.2` ile fine-tune, `EXP_AI_008`)
- Branch: `feature/ai-i8-finetune-v0.2`
- Amaç: önceden sabitlenmiş kriterlerle RF-DETR-N fine-tune (v0.2 train + v0.1 alt küme) ve mevcut görsel model kararı.
- Ortak bileşen: None (`ai/train`, `ai/datasets/tools`, `ai/experiments`).
- Planlanan dosyalar: `ai/datasets/tools/export_rfdetr_mix.py`, `ai/train/train_rfdetr.py` (`--layout`), `ai/experiments/EXP_AI_008/`, AI workspace kayıtları (Hat I), `people/mustafa_ilker_cinar/{MVP_PLAN,AI_WORKLOG}.md`.
- Mevcut kontrol noktası: I8 DONE; teslim `develop`a PR ile.
- Son doğrulama: 2026-11-07 eğitim (temiz `a9bc0b8`), ft/zs değerlendirme v0.2 ve v0.1 test; repository validator'ları.
- Sonraki adım: PR merge; I6 RGB–LiDAR renklendirme (Current MVP); fine-tune dağıtımı İlker onayıyla ayrı görev.
- Çakışma kontrolü: 2026-11-07; dosyalar Hat I'e ait.

Önceki görevler: `AI-DATASET-002` (I5) PR #17 `e37a442`. `AI-OPPOINT-001` PR #16 `b956634`. `AI-SIMLIVE-001` PR #15 `92dfec5`. `AI-DETNODE-001` (I4) PR #14 `329fd6a`. `AI-ONNX-001` (I3) PR #12 `3160473`. `AI-BASELINE-001` (I2) PR #5/#6/#7. `AI-DATASET-001` (I1) PR #4 `3357ad8`. `AI-ENV-001` PR #1 `7a9beeb`. Ayrıntı `WORKLOG.md`.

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
