# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-11-04
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-ONNX-001 (MVP I3)
- Branch: `feature/ai-i3-onnx`
- Amaç: Mevcut görsel modeli (zero-shot RF-DETR-N, 4 sınıf) ONNX'e çevirmek, `rfdetr`siz ön/son işlemle doğrulamak, aynı ortamda masaüstü zamanlaması (`EXP_AI_004`).
- Ortak bileşen: None (ekip imajı değişmedi; export paketleri `~/ika_data/pyenv/exp_ai_004`).
- Planlanan dosyalar: `ai/eval/eval_rfdetr_onnx.py`, `ai/eval/requirements-exp-ai-004.lock.txt`, `ai/experiments/EXP_AI_004/`, AI workspace kayıtları (yalnız Hat I), `people/mustafa_ilker_cinar/{AI_WORKLOG,MVP_PLAN}.md`.
- Mevcut kontrol noktası: I3 tamamlandı. ONNX test AP 0.4044 = PyTorch; güvenli tespitler birebir; CPU 77–90 ms, GPU PyTorch 17.4 ms. Teslim `develop`a PR ile.
- Son doğrulama: 2026-11-04 `EXP_AI_004` (temiz commit `1fa51d1`; PyTorch koşusu `3b3f0d4`).
- Sonraki adım: PR merge; ardından I4 `/perception/detections` ROS 2 node (Oğuzhan R3 Gazebo kamerası). MVP plan revizyonu (renklendirme) İlker onayı bekliyor.
- Çakışma kontrolü: 2026-11-04 tarandı; Baran'ın PR #11'i (Hat B, `ground_anomaly_dataset_v0.1`) açık; bu görev yalnız Hat I satırlarını düzenler.

Önceki görevler: `AI-BASELINE-001` (MVP I2) DONE, PR #5 `0e79943`, PR #6 `eca2140`, PR #7 `d0a6ca0`. `AI-DATASET-001` (I1) PR #4 `3357ad8`. `AI-ENV-001` PR #1 `7a9beeb`. Ayrıntı `WORKLOG.md`.

## Hat B — Baran Azabağaoğlu (zemin anomalisi)

Status: IDLE

- Son güncelleme: 2026-10-21
- Görev sahibi: None (Baran'ın iş bölümü onayı bekleniyor; `HANDOFF.md`)
- Çalışan AI/kişi: None
- Görev kimliği: None (önerilen ilk görev: B1 `ground_anomaly_dataset_v0.1` spesifikasyonu)
- Planlanan dosyalar: None
- Sonraki adım: Baran iş bölümünü onaylar ve `feature/ai-ground-anomaly-*` branch'inde B1'i açar.
