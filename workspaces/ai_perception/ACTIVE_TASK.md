# Aktif Görev - AI / Perception

İki paralel hat vardır (iş bölümü: [README.md](README.md)). Her hat kendi görevini, sahibini ve dosyalarını ayrı yazar; aynı ortak dosya iki hatta aynı anda sahiplenilmez.

## Hat I — Mustafa İlker Çınar (görsel algılama)

Status: ACTIVE

- Son güncelleme: 2026-10-21
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip, İlker'in talebi ve onayıyla
- Görev kimliği: AI-BASELINE-001 (MVP I2)
- Branch: `feature/ai-i2-finetune` (part 1 PR #5 `0e79943`, part 2 PR #6 `eca2140`)
- Amaç: `dataset_v0.1` test split'inde pretrained detection baseline'ları (`EXP_AI_001` torchvision referansı, `EXP_AI_002` YOLOX-S / RF-DETR-N), ardından seçilen modelle fine-tune.
- Ortak bileşen: `docker/Dockerfile.ai` (bu görev sahipleniyor: `pycocotools` eklendi; ileride YOLOX/RF-DETR bağımlılıkları). `ai/eval/`, `ai/experiments/`.
- Planlanan dosyalar: `docker/Dockerfile.ai`, `docs/04_software/DOCKER_AND_DEVCONTAINER.md`, `ai/eval/*` (incl. `requirements-exp-ai-002.lock.txt`), `ai/experiments/EXP_AI_00*/`, AI workspace kayıtları, `people/mustafa_ilker_cinar/{AI_WORKLOG,MVP_PLAN}.md`.
- Mevcut kontrol noktası: Fine-tune modeli RF-DETR-N (İlker kararı ekibe bıraktı). Eğitim ortamı `~/ika_data/pyenv/exp_ai_003` + RF-DETR düzeni hazır; 1 epoch deneme bellek/hız ölçümü sonrası durduruldu (bilgisayar kapanıyor).
- Son doğrulama: 2026-10-21 yeni `ika-dev-ai` (`sha256:78d93752f309…`): numpy 1.26.4, cv2 4.5.4, torch 2.14.1+cu130 CUDA, cv_bridge, vision_msgs, onnx/onnxruntime 1.23.2, pycocotools 2.0.11; `EXP_AI_001` iki koşuda byte-identical tespitler.
- Sonraki adım: Bilgisayar açıkken `EXP_AI_003` 10 epoch fine-tune başlatmak (~2-2.5 saat; komut İlker MVP planı I2 'Son oturum'). Eğitim paketleri ekip imajına eklenmiyor (dağıtım ONNX + mevcut onnxruntime).
- Çakışma kontrolü: 2026-10-21'de diğer `ACTIVE_TASK.md` kayıtları tarandı; `docker/Dockerfile.ai` başka aktif görevde sahiplenilmemiş.

Önceki görevler: `AI-DATASET-001` (MVP I1) DONE, PR #4 ile `origin/develop`a `3357ad8`. `AI-ENV-001` DONE, PR #1 `7a9beeb`. Ayrıntı `WORKLOG.md`.

## Hat B — Baran Azabağaoğlu (zemin anomalisi)

Status: IDLE

- Son güncelleme: 2026-10-21
- Görev sahibi: None (Baran'ın iş bölümü onayı bekleniyor; `HANDOFF.md`)
- Çalışan AI/kişi: None
- Görev kimliği: None (önerilen ilk görev: B1 `ground_anomaly_dataset_v0.1` spesifikasyonu)
- Planlanan dosyalar: None
- Sonraki adım: Baran iş bölümünü onaylar ve `feature/ai-ground-anomaly-*` branch'inde B1'i açar.
