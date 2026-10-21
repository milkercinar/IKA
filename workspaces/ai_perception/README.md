# AI / Perception Workspace

Owners: Mustafa İlker Çınar + Baran Azabağaoğlu. Every task names the actual owner. The temporary 2026-10-14 reassignment was superseded on 2026-10-16; Muhammed Ali is not a project member. Historical worklog entries remain historical evidence only.

Core: dataset standard, front-camera detection/segmentation and stable `/perception/detections`; plus normalized ground-reading filtering/clustering, uncertainty/evidence and stable `/perception/ground_anomalies`. Jetson ONNX/TensorRT benchmarking follows hardware availability. Optional later: VLM/LLM high-level intelligence and RGB–LiDAR fusion after core acceptance.

## İş Bölümü (2026-10-21)

İlker'in talebiyle iki çekirdek akış eşit bölündü; Baran'ın onayı `HANDOFF.md` üzerinden bekleniyor. Her görev yine gerçek sahibini yazar.

| Hat | Sahip | Kapsam | Çıktı |
| --- | --- | --- | --- |
| I — Görsel | Mustafa İlker Çınar | `dataset_v0.1`, offline baseline/fine-tune (`EXP_AI_###`), ONNX masaüstü ölçümü, detection node, Gazebo kamera testi | `/perception/detections` |
| B — Zemin anomalisi | Baran Azabağaoğlu | `ground_anomaly_dataset_v0.1` spesifikasyonu, offline test-fixture okuma üreteci, deterministik filtre + kümeleme baseline (`EXP_GROUND_###`), anomaly node, Gazebo sentetik dedektör testi | `/perception/ground_anomalies` |

B hattı önerilen sıra: B1 dataset/metrik spesifikasyonu -> B2 seed'li offline test-fixture üreteci -> B3 deterministik filtre/kümeleme baseline (`EXP_GROUND_001`) -> B4 `/perception/ground_anomalies` node + contract testleri ve Oğuzhan R14 handoff'u -> B5 Oğuzhan R3 sentetik dedektörüyle canlı test -> B6 isteğe bağlı ML.

B2 kuralı: Üreteç yalnız birim test/fixture içindir; dosya üretir, canonical `/sensors/ground_detector/reading` topic'ine yayın yapmaz, launch'lara girmez ve Oğuzhan'ın Gazebo sentetik dedektörünün yerine geçmez. Kaynak modu `fake` olarak etiketlenir; parametreler R3 ile hizalanmak üzere Rover Core'a handoff edilir.

Ortak kurallar: Her kişi diğerinin PR'ını review eder. `docker/Dockerfile.ai` veya `rover_perception` paket yapısı gibi ortak dosyalara ilk ihtiyaç duyan, `ACTIVE_TASK.md` içinde "Ortak bileşen" olarak sahiplenir. Kişisel günlükler ayrıdır; İlker'in planı `people/mustafa_ilker_cinar/MVP_PLAN.md`.

Start with `docs/01_team/ONBOARDING_AI_PERCEPTION.md`, [CONTRACT_USAGE.md](CONTRACT_USAGE.md), `AI_ARCHITECTURE.md`, `DATASET_STANDARD.md` and Interface v1. Personal ROS/Gazebo runtime profiles are `ilker` and `baran` for isolation.

Every AI session must update `ACTIVE_TASK.md`, `STATUS.md`, append `WORKLOG.md`, and create/update `HANDOFF.md` when another area is needed before it ends.
