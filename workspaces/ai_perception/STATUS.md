# Status - AI / Perception

Son güncelleme: 2026-11-07

- Ana sorumlular: Mustafa İlker Çınar + Baran Azabağaoğlu
- Genel durum: IN_PROGRESS (İlker Hat I I5 tamamlandı, I6 renklendirme sırada; Baran Hat B B1 PR #11 merge edildi, B3 baseline `EXP_GROUND_001` tamamlandı, B4 anomaly node sırada)
- Güncel aşama: SIMULATION/DATA-ONLY. Exact camera input, detection output, QoS/frame, Gateway ownership and laptop-vs-Jetson boundary documented; no camera, Jetson or other project hardware is selected, ordered, received or available.
- Tamamlanan: 
  - Role onboarding, `CONTRACT_USAGE.md`, detection JSON Schema/example and mandatory model/dataset metadata rules.
  - AI-ENV-001: `Dockerfile.ai` pinned (`numpy<2`, torch 2.14.1+cu130, torchvision 0.29.1, onnx/onnxruntime 1.23.2) and verified on İlker's GPU laptop; integrated into `origin/develop` via PR #1 (`7a9beeb`).
  - AI-DATASET-001: görsel `dataset_v0.1` (COCO 2017; `person/car/truck/backpack`; 8000/1000/1994) PR #4 ile `3357ad8`.
  - AI-BASELINE-001 (I2): zero-shot ve fine-tune baseline'ları (`EXP_AI_001`, `EXP_AI_002`, `EXP_AI_003`); seçilen model zero-shot RF-DETR-N.
  - AI-ONNX-001 (I3): ONNX export ve eşdeğerlik (`EXP_AI_004`), PR #12 ile `3160473`.
  - AI-DETNODE-001 (I4): `/perception/detections` ROS 2 node, PR #14 ile `329fd6a`.
  - AI-SIMLIVE-001 (I5 ilk dilim): Gazebo canlı test ve en yeni kare politikası (`EXP_AI_005`), PR #15 ile `92dfec5`.
  - AI-OPPOINT-001: Eşik değerinde precision/recall (`EXP_AI_006`), PR #16 ile `b956634`.
  - AI-DATASET-002 (I5 ikinci dilim): `dataset_v0.2` Gazebo render ve `EXP_AI_007`, PR #17 ile `e37a442`.
  - AI-GROUND-001 (B1): Baran Azabağaoğlu Hat B'yi açtı. `ground_anomaly_dataset_v0.1` spesifikasyonu, veri şeması, hedef tipleri, metrik tanımları, `build_ground_anomaly_dataset.py` ve `validate_ground_dataset.py` tamamlandı. PR #11 develop dalına merge edildi (`90ec6a8`).
  - AI-GROUND-002 (B3): Baran Azabağaoğlu Hat B deterministik filtreleme ve uzamsal-zamansal kümeleme baseline'ını (`ground_clustering.py` ve `eval_ground_anomaly_baseline.py`) geliştirdi. `EXP_GROUND_001` deneyi tamamlandı: Val splitinde Recall 1.0000, Precision 1.0000, F1 1.0000, CLE ortalama 0.1413 m; Test splitinde Recall 1.0000 (43/43 hedef), Precision 0.9773, F1 0.9885, CLE ortalama 0.1332 m, 95. persentil 0.2153 m; Belirsizlik kalibrasyon oranı %95.35; Bozulmuş okuma reddi %100.0 (2004/2004). Çıktı payload'ı `perception_ground_anomalies.schema.json` ile tam uyumlu doğrulandı.
- Devam eden: 
  - Hat B: Baran Azabağaoğlu B4 `/perception/ground_anomalies` ROS 2 node'u (`rover_perception`) ve contract testleri.
  - Hat I: İlker hattı `dataset_v0.2` sonrası I6 renklendirme hazırlığı. Deadline: AI W01–W03 karşılandı.
- Sıradaki: 
  - Baran: B4 `/perception/ground_anomalies` ROS 2 node'u ve Oğuzhan R14 handoff'u; B5 Gazebo canlı dedektör testi.
  - İlker: I6 RGB–LiDAR renklendirme (W04, 16–22 Kas; Oğuzhan ile); isteğe bağlı v0.2 train ile fine-tune.
- Engeller: Camera/Jetson/ground-detector exact models, visual/anomaly label policy, physical signal behavior and actual JetPack stack TBD. Current AI work uses public/synthetic/Gazebo/replay/inert data plus laptop tooling.
- Son doğrulama: 2026-11-07 `eval_ground_anomaly_baseline.py --split all` ile EXP_GROUND_001 tamamlandı; `validate_repository.py` ve `validate_person_history.py` tam geçti.

Not: 2026-10-16 sonrası aktif AI/Perception owners İlker + Baran'dır. 2026-10-14 geçici rol kaydı superseded edilmiştir.
Not: A future camera/Jetson requirement does not mean Oğuzhan selected, ordered or received that hardware.
