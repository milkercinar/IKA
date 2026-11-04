# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-11-04
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-OPPOINT-001 (deadline W02 açığı: eşik değerinde precision/recall)
- Branch: `feature/ai-operating-point`
- Amaç: node'un `score_threshold` değerinin `dataset_v0.1` test üzerinde ne anlama geldiğini ölçmek (`EXP_AI_006`); model çalıştırılmaz.
- Ortak bileşen: None (yalnız `ai/eval`, `ai/experiments`, `rover_perception/README.md`).
- Planlanan dosyalar: `ai/eval/operating_point.py`, `ai/experiments/EXP_AI_006/`, `ros2_ws/src/rover_perception/README.md`, AI workspace kayıtları (Hat I), `people/mustafa_ilker_cinar/AI_WORKLOG.md`.
- Mevcut kontrol noktası: ölçüm ve kayıt tamamlandı; teslim `develop`a PR ile.
- Son doğrulama: 2026-11-04 `operating_point.py` `ika-dev-ai` içinde; `validate_repository.py`.
- Sonraki adım: PR merge; ardından I5 ikinci dilim `dataset_v0.2`.
- Çakışma kontrolü: 2026-11-04; dosyalar Hat I'e ait, başka aktif görev yok.

Önceki görevler: `AI-SIMLIVE-001` (I5 ilk dilim) PR #15 `92dfec5`. `AI-DETNODE-001` (I4) PR #14 `329fd6a`. `AI-ONNX-001` (I3) PR #12 `3160473`. `AI-BASELINE-001` (I2) PR #5/#6/#7. `AI-DATASET-001` (I1) PR #4 `3357ad8`. `AI-ENV-001` PR #1 `7a9beeb`. Ayrıntı `WORKLOG.md`.

## Hat B — Baran Azabağaoğlu (zemin anomalisi)

Status: IDLE

- Son güncelleme: 2026-10-21
- Görev sahibi: None (Baran'ın iş bölümü onayı bekleniyor; `HANDOFF.md`)
- Çalışan AI/kişi: None
- Görev kimliği: None (önerilen ilk görev: B1 `ground_anomaly_dataset_v0.1` spesifikasyonu)
- Planlanan dosyalar: None
- Sonraki adım: Baran iş bölümünü onaylar ve `feature/ai-ground-anomaly-*` branch'inde B1'i açar.
