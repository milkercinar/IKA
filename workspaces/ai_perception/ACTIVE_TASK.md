# Aktif Görev - AI / Perception

Status: DONE

- Son güncelleme: 2026-10-21
- Güncel alan sorumluları: İlker + Baran
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip; İlker'in talebi ve onayıyla. Pip pin satırını İlker yazdı; yazım hatası düzeltmesi ve doğrulama ekip.
- Görev kimliği: AI-ENV-001
- Branch: `feature/ai-env-pin` (merged and deleted); feature commit `e057fd3` + merge `a68c563`. Integrated into `origin/develop` via PR #1 merge commit `7a9beeb` (2026-10-09, merged by İlker; CI `validate` passed). Shared.
- Amaç: Generic laptop AI image'ında NumPy 2 / Jammy OpenCV-cv_bridge çakışmasını gidermek, Python paket sürümlerini sabitlemek ve container içinde GPU erişimini doğrulamak.
- Ortak bileşen: `docker/Dockerfile.ai` (AI Dev Container ve Compose `ai` profili bunu kullanır).
- Değişen dosyalar: `docker/Dockerfile.ai`, `docs/04_software/DOCKER_AND_DEVCONTAINER.md`, AI workspace kayıtları, `people/mustafa_ilker_cinar/AI_WORKLOG.md`.
- Mevcut kontrol noktası: Tamamlandı ve paylaşıldı; ayrıntı `WORKLOG.md`. 2026-10-21 kayıt senkronu `feature/ai-env-record-sync` ile yapıldı.
- Son doğrulama: İlker'in laptop'ında (host Ubuntu 24.04.4, driver 595.99.02) `ika-dev-ai` container içinde torch CUDA, cv2, cv_bridge, vision_msgs, onnx/onnxruntime import ve CUDA matmul geçti.
- Sonraki adım: Bu geçmiş görev tamamlandı. Yeni `dataset_v0.1` görevi İlker veya Baran gerçek sahibiyle ayrı açılır.
- Çakışma kontrolü: Diğer `ACTIVE_TASK.md` kayıtları IDLE/DONE; `docker/Dockerfile.ai` başka aktif görevde sahiplenilmemiş.
