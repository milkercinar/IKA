# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-10-21
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-DATASET-001 (MVP I1)
- Branch: `feature/ai-dataset-v0.1` (bu kayıt `feature/ai-workplan-record-sync` ile açıldı)
- Amaç: Değiştirilemez görsel `dataset_v0.1` tanımı: sınıflar, kaynak/lisans, provenance, seed'li split, checksum ve validator.
- Ortak bileşen: Yeni `ai/datasets/` ürün klasörü (ilk sahibi bu görev). `docker/Dockerfile.ai` bu görevde sahiplenilmedi.
- Planlanan dosyalar: `ai/README.md`, `ai/datasets/dataset_v0.1/{README.md,build_config.yaml,metadata/*,splits/*}`, `ai/datasets/tools/{build_coco_subset,validate_dataset}.py`, AI workspace kayıtları, `people/mustafa_ilker_cinar/{AI_WORKLOG,MVP_PLAN}.md`. Ham/işlenmiş veri repo dışında `~/ika_data/datasets/dataset_v0.1/`.
- Mevcut kontrol noktası: `dataset_v0.1` üretildi ve doğrulandı; teslim bekliyor (branch PR #3'ün üzerine kurulu, PR #3 merge sonrası `develop`a PR).
- Son doğrulama: 2026-10-21 `validate_dataset.py --with-data --check-images` (10997 checksum), container'da 10994 görsel decode/boyut, host vs container byte-identical build.
- Sonraki adım: PR #3 merge edilince `origin/develop`u bu branch'e birleştirip push etmek ve `develop`a PR açmak.
- Çakışma kontrolü: 2026-10-21'de diğer bütün `ACTIVE_TASK.md` kayıtları tarandı; `ai/datasets/` başka görevde sahiplenilmemiş.

Önceki görev: `AI-ENV-001` DONE; `feature/ai-env-pin` PR #1 ile `origin/develop`a `7a9beeb` olarak entegre (2026-10-09, İlker merge etti, CI `validate` geçti). Ayrıntı `WORKLOG.md`.

## Hat B — Baran Azabağaoğlu (zemin anomalisi)

Status: IDLE

- Son güncelleme: 2026-10-21
- Görev sahibi: None (Baran'ın iş bölümü onayı bekleniyor; `HANDOFF.md`)
- Çalışan AI/kişi: None
- Görev kimliği: None (önerilen ilk görev: B1 `ground_anomaly_dataset_v0.1` spesifikasyonu)
- Planlanan dosyalar: None
- Sonraki adım: Baran iş bölümünü onaylar ve `feature/ai-ground-anomaly-*` branch'inde B1'i açar.
