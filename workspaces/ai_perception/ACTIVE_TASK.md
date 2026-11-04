# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-10-26
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-BASELINE-001 (MVP I2)
- Branch: `feature/ai-i2-finetune` (part 1 PR #5 `0e79943`, part 2 PR #6 `eca2140`)
- Amaç: `dataset_v0.1` test split'inde pretrained detection baseline'ları (`EXP_AI_001` torchvision referansı, `EXP_AI_002` YOLOX-S / RF-DETR-N), ardından seçilen modelle fine-tune.
- Ortak bileşen: `docker/Dockerfile.ai` (bu görev sahipleniyor: `pycocotools` eklendi; ileride YOLOX/RF-DETR bağımlılıkları). `ai/eval/`, `ai/experiments/`.
- Planlanan dosyalar: `docker/Dockerfile.ai`, `docs/04_software/DOCKER_AND_DEVCONTAINER.md`, `ai/eval/*` (incl. `requirements-exp-ai-002.lock.txt`), `ai/experiments/EXP_AI_00*/`, AI workspace kayıtları, `people/mustafa_ilker_cinar/{AI_WORKLOG,MVP_PLAN}.md`.
- Mevcut kontrol noktası: I2 tamamlandı. `EXP_AI_003` RF-DETR-N fine-tune test AP 0.391 < zero-shot 0.404; mevcut görsel model zero-shot RF-DETR-N. Teslim `develop`a PR ile.
- Son doğrulama: 2026-10-21 yeni `ika-dev-ai` (`sha256:78d93752f309…`): numpy 1.26.4, cv2 4.5.4, torch 2.14.1+cu130 CUDA, cv_bridge, vision_msgs, onnx/onnxruntime 1.23.2, pycocotools 2.0.11; `EXP_AI_001` iki koşuda byte-identical tespitler.
- Sonraki adım: PR merge; ardından I3 ONNX export (`EXP_AI_004`) yeni görev olarak açılır. MVP plan revizyonu (renklendirme) İlker onayı bekliyor.
- Çakışma kontrolü: 2026-10-21'de diğer `ACTIVE_TASK.md` kayıtları tarandı; `docker/Dockerfile.ai` başka aktif görevde sahiplenilmemiş.

Önceki görevler: `AI-DATASET-001` (MVP I1) DONE, PR #4 ile `origin/develop`a `3357ad8`. `AI-ENV-001` DONE, PR #1 `7a9beeb`. Ayrıntı `WORKLOG.md`.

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
