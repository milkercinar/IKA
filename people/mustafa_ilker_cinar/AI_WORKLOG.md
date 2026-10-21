# Mustafa İlker Çınar — AI Faaliyet Günlüğü

Newest-first, append-only-by-entry. Yeni kayıt işaretin hemen altına eklenir.

<!-- AI_WORKLOG_ENTRIES_START -->

## 2026-10-21 19:50 +03 — AI-PLAN-001 — İş bölümü, MVP planı ve AI-DATASET-001 açılışı

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar. Kararları İlker verdi: iş bölümünü eşit ikiye bölme talebi, offline fixture üreteci önerisinin kabulü, inert işaret sınıfının eklenmesi ve kişisel MVP planı. Bölme ve plan metnini Mustafa İlker Çınar hazırladı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: 2026-10-16 mine-aware kapsam değişikliğinden sonra AI/Perception işini Baran ile eşit bölmek, İlker için MVP planı açmak, görsel `dataset_v0.1` görevini (AI-DATASET-001, MVP I1) başlatmak. Kod, contract veya dataset dosyası değişmedi.
- Başlangıç durumu: `origin/develop` `ac52fe7`. AI workspace'te sahipsiz ground-anomaly HANDOFF, tek-görevli `ACTIVE_TASK.md`, kişisel plan yok. Baran (`gfbaran`) GitHub collaborator listesinde.
- Ayrıntılı yapılanlar: (1) İş bölümü: Hat I İlker görsel algılama (`dataset_v0.1` -> `/perception/detections`, `EXP_AI_###`); Hat B Baran zemin anomalisi (`ground_anomaly_dataset_v0.1` -> `/perception/ground_anomalies`, `EXP_GROUND_###`, B1-B6). Baran'ın onayı HANDOFF ile istendi; Baran'ın günlüğüne yazılmadı. (2) Fixture kararı: R3'ü beklemeden B hattında yalnız birim test amaçlı, dosya üreten, canonical topic'e yayın yapmayan seed'li okuma üreteci; Oğuzhan R3 ile parametre hizalaması için HANDOFF açıldı. (3) `people/mustafa_ilker_cinar/MVP_PLAN.md` (I0 DONE, I1 IN_PROGRESS, I2-I5 TODO, I6 GATED, C1/C2 koordinasyon) oluşturuldu ve registry/profile/people README'ye bağlandı. (4) `ACTIVE_TASK.md` iki hatlı yapıldı; Hat I `AI-DATASET-001` ACTIVE. (5) I1 kararları kaydedildi: public lisanslı kaynak, COCO-eşlenebilir çekirdek + inert işaret sınıfı (kaynak yoksa v0.2'ye kayıtlı erteleme), COCO JSON, Git'te yalnız metadata `ai/datasets/dataset_v0.1/`, veri `~/ika_data/`. (6) AI `HANDOFF.md` içindeki eskimiş "açık teslim yok" satırı kaldırıldı.
- Değiştirilen/oluşturulan dosyalar: `people/mustafa_ilker_cinar/MVP_PLAN.md` (yeni), `people/mustafa_ilker_cinar/PROFILE.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`, `people/registry.yaml`, `people/README.md`, `workspaces/ai_perception/{ACTIVE_TASK,STATUS,README,HANDOFF,WORKLOG}.md`.
- Kararlar ve contract etkisi: none (ROS 1.2.0 / MQTT registry 1.1.0 / payload 1.0.0 değişmedi). İş bölümü Baran onayına bağlı bir ekip içi karar önerisidir.
- Doğrulama: Repository validator'ları (`validate_examples`, `validate_repository`, `validate_ros_contract`, `validate_team_workflow`, `validate_person_history` + PR log kontrolü, `validate_hardware_state`) bu branch'te yerelde çalıştırıldı; sonuç PR kanıtında. `show_person_history.py ilker` MVP planını gösteriyor.
- Çalıştırılmayanlar: Dataset indirme/işleme, model, ROS, Gazebo testi yok (planlama görevi).
- Git teslimi: Branch `feature/ai-workplan-record-sync` (base `ac52fe7`; AI-ENV-001 kayıt düzeltmesi commit `103fdcf` ile birlikte). PR into `develop`; entegre commit sonraki görevin kaydında yazılacak, o zamana kadar LOCAL_ONLY_NOT_SHARED.
- Handoff ve bağımlılıklar: Baran -> iş bölümü onayı; Oğuzhan -> fixture/R3 parametre hizalaması (B2'de aktif). Oğuzhan'ın K1 (Baran GitHub erişimi) ve K2 (AI iş bölümü kaydı) maddeleri bu bilgiyle güncellenebilir; onun planına dokunulmadı.
- Açık riskler ve TBD: Baran onayı yok; inert işaret sınıfı için lisanslı public kaynak bulunmayabilir; ekip içi veri paylaşım deposu TBD.
- Sonraki adım: AI-DATASET-001 kapsamında public kaynakların lisans/sınıf uygunluğunu araştırıp `classes.yaml` taslağını çıkarmak.

## 2026-10-21 19:27 +03 — AI-ENV-001 — Delivery record synced to integrated commit `7a9beeb`

- Kayıt durumu: CORRECTION
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar, İlker'in talebiyle ("Aşama 0"). İlker PR #1'i 2026-10-09'da kendisi merge etmişti; Mustafa İlker Çınar yalnız kayıtları doğruladı ve güncelledi.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: AI-ENV-001 kayıtlarındaki `LOCAL_ONLY_NOT_SHARED` ifadesini gerçek entegrasyon kanıtıyla güncellemek ve kayıt tutarsızlıklarını düzeltmek. Kod, contract, Dockerfile veya ortam değişikliği yok.
- Başlangıç durumu: `origin/develop` `ac52fe7`. AI `ACTIVE_TASK.md`, AI `WORKLOG.md` ve bu günlüğün AI-ENV-001 kaydı hâlâ "push + PR pending / LOCAL_ONLY_NOT_SHARED" diyordu; oysa PR #1 2026-10-09'da merge edilmişti.
- Ayrıntılı yapılanlar: Git/GitHub kanıtı doğrulandı: `git branch -r --contains e057fd3` -> `origin/develop`; `gh pr view 1` -> merged by `milkercinar` 2026-10-09 08:27:39Z (11:27 +03), merge commit `7a9beeb`; `gh pr checks 1` -> `validate` pass; `feature/ai-env-pin` yerelde ve GitHub'da silinmiş. Güncel durum belgeleri (`ACTIVE_TASK.md`, `STATUS.md`) doğrudan düzeltildi. Append-only kayıtlardaki (AI `WORKLOG.md`, bu günlük) eski `LOCAL_ONLY_NOT_SHARED` cümlesi silinmedi; yanına tarihli "superseded" teslim notu eklendi. Düzeltme 1: Önceki AI-ENV-001 kaydının başlık saati `13:30 +03` hatalıdır; feature commit `e057fd3` 11:11 +03, merge `a68c563` 11:17 +03 ve PR merge 11:27 +03'tür, dolayısıyla kayıt en geç 11:17 civarında yazılmıştır. Başlık geçmiş kanıtı olarak korunmuş, düzeltme burada yapılmıştır. Düzeltme 2 (yalnız not): Önceki workspace kaydı imaj boyutunu "3.64 GB" yazıyor; 2026-10-09'da `docker images` `ika-dev-ai:latest` için 11.2 GB gösterdi. "3.64 GB" değerinin neyi ölçtüğü doğrulanamadı.
- Değiştirilen/oluşturulan dosyalar: `workspaces/ai_perception/ACTIVE_TASK.md`, `workspaces/ai_perception/STATUS.md`, `workspaces/ai_perception/WORKLOG.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`.
- Kararlar ve contract etkisi: none.
- Doğrulama: Yukarıdaki Git/`gh` kanıtları 2026-10-21'de okundu. `ika-dev-ai` GPU/import kontrolü 2026-10-09 oturumunda tekrar geçti (torch 2.14.1+cu130 CUDA True, cv2 4.5.4, cv_bridge, vision_msgs, onnx/onnxruntime 1.23.2). Repository validator sonuçları bu branch'in PR kanıtında.
- Çalıştırılmayanlar: Dockerfile/imaj yeniden build edilmedi (değişiklik yok); model, dataset, Gazebo veya donanım testi yok.
- Git teslimi: Branch `feature/ai-env-record-sync` (base `ac52fe7`); PR into `develop` ile teslim edilecek. Entegre commit, merge sonrası bir sonraki AI görevinin kaydında yazılacak; o zamana kadar bu düzeltme LOCAL_ONLY_NOT_SHARED.
- Handoff ve bağımlılıklar: None. Baran, `develop` güncel olduğunda `ika-dev-ai` imajını yeniden build etmeli; GPU için host driver >= 580 + NVIDIA Container Toolkit + yerel `gpus: all` override gerekir.
- Açık riskler ve TBD: Mine-aware kapsam değişikliği (ADR 2026-10-16) sonrası ilk AI görevinin seçimi ve İlker/Baran iş paylaşımı henüz kaydedilmedi.
- Sonraki adım: İlker/Baran görev paylaşımını kararlaştırıp ilk görevi (`dataset_v0.1` veya `ground_anomaly_dataset_v0.1`) gerçek sahibiyle `feature/ai-*` branch'inde açmak.

## 2026-10-09 13:30 +03 — AI-ENV-001 — Laptop AI container pinned and GPU-verified

- Kayıt durumu: COMPLETED
- İnsan sahibi: Mustafa İlker Çınar
- İşi yapan: Mustafa İlker Çınar together with İlker. İlker installed Docker, NVIDIA Container Toolkit and host driver 595 and wrote the pip pin line; Mustafa İlker Çınar diagnosed the failures, fixed the `ppython3` typo, wrote comments/docs/records, resolved the `origin/develop` merge conflict and ran verification.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: İlker asked to set up his Ubuntu 24.04.4 laptop for AI/Perception work. Scope: host tooling (Docker, NVIDIA toolkit, driver), personal `.env`/local Compose override, and making the generic laptop `ika-dev-ai` image usable with GPU. No contract, topic, schema or hardware state change.
- Başlangıç durumu: No Docker; host NVIDIA driver 535 (CUDA 12.2) with a broken `linux-modules-nvidia-535` upgrade blocking unattended-upgrades. Unpinned `Dockerfile.ai` pip install pulled torch 2.14.1 (CUDA 13.0) and NumPy 2.2.6, so `torch.cuda` failed and `import cv2`/cv_bridge crashed against Jammy NumPy 1.x builds.
- Ayrıntılı yapılanlar: Host: Docker 29.8.2 + Compose, NVIDIA Container Toolkit, `nvidia-driver-595-open` (595.99.02, CUDA 13.2). Local-only (gitignored): `.env` from `compatibility/env/ilker.env.example` (validated), `docker/docker-compose.override.yml` with `gpus: all` for `ai`/`sim`. Repo: `Dockerfile.ai` pip line pinned to `numpy<2`, torch 2.14.1, torchvision 0.29.1, onnx 1.23.2, onnxruntime 1.23.2 with a comment on the driver >= 580 requirement; Docker doc updated; `origin/develop` merged into the feature branch and the AI `STATUS.md` conflict resolved keeping develop's SIMULATION/DATA-ONLY wording.
- Değiştirilen/oluşturulan dosyalar: `docker/Dockerfile.ai`, `docs/04_software/DOCKER_AND_DEVCONTAINER.md`, `workspaces/ai_perception/ACTIVE_TASK.md`, `workspaces/ai_perception/STATUS.md`, `workspaces/ai_perception/WORKLOG.md`, `people/mustafa_ilker_cinar/AI_WORKLOG.md`.
- Kararlar ve contract etkisi: none. Image-level package pins only; not a frozen platform/version change and not Jetson evidence.
- Doğrulama: On İlker's laptop (host Ubuntu 24.04.4 amd64, RTX 3050 Ti 4 GB, driver 595.99.02): `docker run --gpus all ubuntu nvidia-smi` passed; `ika-dev-ai` rebuild exit 0; inside the container via Compose `ai` profile, profile ilker (domain 42, `ika_ilker`, `ika-dev-ilker`), user `ika`: numpy 1.26.4, cv2 4.5.4, torch 2.14.1+cu130 `cuda.is_available()=True`, 2048x2048 CUDA matmul finite, cv_bridge 1280x720 bgr8 conversion, `vision_msgs/Detection2DArray` import, onnx/onnxruntime 1.23.2 import. Repository validators: see Git teslimi/PR evidence.
- Çalıştırılmayanlar: Baran's machine; opening `.devcontainer/ai-perception` from VS Code; GPU onnxruntime/TensorRT (image has CPU provider only); any model, dataset, camera, Gazebo or Jetson test.
- Git teslimi: Branch `feature/ai-env-pin`; feature commit `e057fd3` plus merge of `origin/develop` (`7a1c16a`). LOCAL_ONLY_NOT_SHARED until İlker pushes the branch and the PR into `develop` is merged. [2026-10-21 delivery note: superseded — PR #1 merged into `develop` by İlker on 2026-10-09 11:27 +03; integrated commit `7a9beeb` verified on `origin/develop`; see newer `AI-ENV-001` CORRECTION record.]
- Handoff ve bağımlılıklar: Baran should rebuild `ika-dev-ai` after merge; GPU use needs host driver >= 580, NVIDIA Container Toolkit and a local `gpus: all` override.
- Açık riskler ve TBD: 4 GB VRAM limits training model/batch size. onnxruntime is CPU-only here. Jetson board/JetPack/CUDA/TensorRT TBD; project is SIMULATION_ONLY with no hardware.
- Sonraki adım: Push `feature/ai-env-pin`, open the PR into `develop`, and after merge open the `dataset_v0.1` task.

