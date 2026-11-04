# Status - AI / Perception

Son güncelleme: 2026-11-04

- Ana sorumlular: Mustafa İlker Çınar + Baran Azabağaoğlu
- Genel durum: IN_PROGRESS (İlker Hat I model seçimi tamamlandı; Baran Hat B zemin anomalisi veri kümesi ve validatörü tamamlandı)
- Güncel aşama: SIMULATION/DATA-ONLY. Exact camera input, detection output, QoS/frame, Gateway ownership and laptop-vs-Jetson boundary documented; no camera, Jetson or other project hardware is selected, ordered, received or available.
- Tamamlanan: 
  - Role onboarding, `CONTRACT_USAGE.md`, detection JSON Schema/example and mandatory model/dataset metadata rules.
  - AI-ENV-001: `Dockerfile.ai` pinned (`numpy<2`, torch 2.14.1+cu130, torchvision 0.29.1, onnx/onnxruntime 1.23.2) and verified on İlker's GPU laptop; integrated into `origin/develop` via PR #1 (`7a9beeb`).
  - AI-DATASET-001: görsel `dataset_v0.1` (COCO 2017; `person/car/truck/backpack`; 8000/1000/1994) PR #4 ile `3357ad8`.
  - AI-BASELINE-001 (I2): zero-shot ve fine-tune baseline'ları (`EXP_AI_001`, `EXP_AI_002`, `EXP_AI_003`); seçilen model zero-shot RF-DETR-N.
  - AI-GROUND-001 (B1): Baran Azabağaoğlu Hat B'yi açtı. `ground_anomaly_dataset_v0.1` spesifikasyonu, veri şeması, hedef tipleri, metrik tanımları, `build_ground_anomaly_dataset.py` ve `validate_ground_dataset.py` tamamlandı. PR #11 açıldı. İlker'in review önerileri (config-driven mimari, R3 sensör/hata semantiği hizalaması, mount ofseti tek kaynaktan okuma) incelendi, test edildi ve `feature/ai-ground-anomaly-dataset` dalına merge edildi (`3af2988`). Veri kümesi (22 senaryo, 225.726 gözlem, 98 hedef) byte-identical doğrulandı.
- Devam eden: 
  - Hat B: Baran Azabağaoğlu (MVP B2 / B3): offline filtreleme ve kümeleme algoritmaları baseline'ı (`EXP_GROUND_001`).
- Sıradaki: 
  - PR #11'in `develop`a merge edilmesi.
  - İlker: I3 ONNX export + masaüstü ölçüm (`EXP_AI_004`); ardından `/perception/detections` node ve core RGB–LiDAR renklendirme.
  - Baran: B2/B3 offline deterministik filtre ve uzamsal-zamansal kümeleme baseline'ı (`EXP_GROUND_001`), ardından B4 ROS 2 `/perception/ground_anomalies` node entegrasyonu.
- Engeller: Camera/Jetson/ground-detector exact models, visual/anomaly label policy, physical signal behavior and actual JetPack stack TBD. Current AI work uses public/synthetic/Gazebo/replay/inert data plus laptop tooling.
- Son doğrulama: 2026-11-04 `validate_ground_dataset.py` ve `validate_repository.py` tam geçti: 22 senaryo, 225.726 okuma, 98 hedef, %100 ayrık split'ler, SHA-256 bütünlüğü ve güvenlik sınırları geçerli.

Not: 2026-10-16 sonrası aktif AI/Perception owners İlker + Baran'dır. 2026-10-14 geçici rol kaydı superseded edilmiştir.
Not: A future camera/Jetson requirement does not mean Oğuzhan selected, ordered or received that hardware.
