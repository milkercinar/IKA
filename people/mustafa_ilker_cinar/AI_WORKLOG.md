# Mustafa İlker Çınar — AI Faaliyet Günlüğü

Newest-first, append-only-by-entry. Yeni kayıt işaretin hemen altına eklenir.

<!-- AI_WORKLOG_ENTRIES_START -->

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
- Git teslimi: Branch `feature/ai-env-pin`; feature commit `e057fd3` plus merge of `origin/develop` (`7a1c16a`). LOCAL_ONLY_NOT_SHARED until İlker pushes the branch and the PR into `develop` is merged.
- Handoff ve bağımlılıklar: Baran should rebuild `ika-dev-ai` after merge; GPU use needs host driver >= 580, NVIDIA Container Toolkit and a local `gpus: all` override.
- Açık riskler ve TBD: 4 GB VRAM limits training model/batch size. onnxruntime is CPU-only here. Jetson board/JetPack/CUDA/TensorRT TBD; project is SIMULATION_ONLY with no hardware.
- Sonraki adım: Push `feature/ai-env-pin`, open the PR into `develop`, and after merge open the `dataset_v0.1` task.

