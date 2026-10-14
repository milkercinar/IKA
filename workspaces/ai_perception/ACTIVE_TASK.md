# Aktif Görev - AI / Perception

Status: DONE

- Son güncelleme: 2026-10-09
- Güncel alan sorumluları: İlker + Muhammed Ali
- Görev sahibi: Mustafa İlker Çınar
- Çalışan AI/kişi: ekip; İlker'in talebi ve onayıyla. Pip pin satırını İlker yazdı; yazım hatası düzeltmesi ve doğrulama ekip.
- Görev kimliği: AI-ENV-001
- Branch: `feature/ai-env-pin`; commit `e057fd3` + `origin/develop` merge. LOCAL_ONLY_NOT_SHARED: push + PR into `develop` pending.
- Amaç: Generic laptop AI image'ında NumPy 2 / Jammy OpenCV-cv_bridge çakışmasını gidermek, Python paket sürümlerini sabitlemek ve container içinde GPU erişimini doğrulamak.
- Ortak bileşen: `docker/Dockerfile.ai` (AI Dev Container ve Compose `ai` profili bunu kullanır).
- Değişen dosyalar: `docker/Dockerfile.ai`, `docs/04_software/DOCKER_AND_DEVCONTAINER.md`, AI workspace kayıtları, `people/mustafa_ilker_cinar/AI_WORKLOG.md`.
- Mevcut kontrol noktası: Tamamlandı; ayrıntı `WORKLOG.md`.
- Son doğrulama: İlker'in laptop'ında (host Ubuntu 24.04.4, driver 595.99.02) `ika-dev-ai` container içinde torch CUDA, cv2, cv_bridge, vision_msgs, onnx/onnxruntime import ve CUDA matmul geçti.
- Sonraki adım: Bu geçmiş görev tamamlandı. Yeni `dataset_v0.1` görevi İlker veya Muhammed Ali gerçek sahibiyle ayrı açılır; Baran Ground Station workspace'ini kullanır.
- Çakışma kontrolü: Diğer `ACTIVE_TASK.md` kayıtları IDLE/DONE; `docker/Dockerfile.ai` başka aktif görevde sahiplenilmemiş.
