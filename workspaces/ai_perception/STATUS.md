# Status - AI / Perception

Son güncelleme: 2026-11-04

- Ana sorumlular: Mustafa İlker Çınar + Baran Azabağaoğlu
- Genel durum: IN_PROGRESS (İlker Hat I I5 tamamlandı, I6 renklendirme sırada; Baran Hat B B1 veri kümesi ve validatörü tamamlandı, PR #11 merge bekliyor)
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
  - AI-COLORIZE-001 (I6): ön kamera RGB–LiDAR renklendirme node'u ve `EXP_FUSION_001`.
  - AI-DEPLOY-001 (I9): fine-tune modeli node'da (model kartları `ai/models/`, `EXP_AI_009`).
  - AI-FINETUNE-002 (I8): `dataset_v0.2` ile fine-tune (`EXP_AI_008`); önceden sabitlenmiş üç kriter geçti (v0.2 test AP 0.607→0.681, backpack AP 0.392→0.712, backpack recall@0.5 0.18→0.90; v0.1 test AP 0.404→0.391); bedeli simde araç precision düşüşü. Fine-tune aday; node hâlâ zero-shot ONNX.
  - AI-GROUND-001 (B1): Baran Azabağaoğlu Hat B'yi açtı. `ground_anomaly_dataset_v0.1` spesifikasyonu, veri şeması, hedef tipleri, metrik tanımları, `build_ground_anomaly_dataset.py` ve `validate_ground_dataset.py` tamamlandı. PR #11 açıldı. İlker'in review önerileri (config-driven mimari, R3 sensör/hata semantiği hizalaması, mount ofseti tek kaynaktan okuma) incelendi, test edildi ve merge edildi (`3af2988`). Veri kümesi (22 senaryo, 225.726 gözlem, 98 hedef) byte-identical doğrulandı.
- Devam eden: 
  - Hat B: Baran Azabağaoğlu (MVP B1 PR #11 develop merge sonrası B2 / B3): offline filtreleme ve kümeleme algoritmaları baseline'ı (`EXP_GROUND_001`).
  - Hat I: İlker hattı `AI-LOCALIZE-001` (I10, W05) DONE: `EXP_FUSION_002` tespit+LiDAR konumu önceden sabitlenmiş üç hedefi geçti (destek %100, yatay hata medyan 0.15 m; sabit ön-yüzey sapması); konum yayını için ADR/şema önerisi HANDOFF'ta. I6 (#21) ve rehber/demo (#22) merge bekliyor. Takvim: 2026-11-25 W05; yazılım son tarihine 6 hafta.
- Sıradaki: 
  - Baran: B2/B3 offline deterministik filtre ve uzamsal-zamansal kümeleme baseline'ı (`EXP_GROUND_001`), ardından B4 ROS 2 `/perception/ground_anomalies` node entegrasyonu.
  - İlker: Zeynep/Oğuzhan'dan renkli nokta alan düzeni yanıtı; W05 renkli bulut ile tespit tutarlılığı ve sürüş sırasında ölçüm; sonraki plan İlker ile.
- Engeller: Camera/Jetson/ground-detector exact models, visual/anomaly label policy, physical signal behavior and actual JetPack stack TBD. Current AI work uses public/synthetic/Gazebo/replay/inert data plus laptop tooling.
- Son doğrulama: 2026-11-04 `validate_ground_dataset.py` ve `validate_repository.py` tam geçti: 22 senaryo, 225.726 okuma, 98 hedef, %100 ayrık split'ler, SHA-256 bütünlüğü ve güvenlik sınırları geçerli.

Not: 2026-10-16 sonrası aktif AI/Perception owners İlker + Baran'dır. 2026-10-14 geçici rol kaydı superseded edilmiştir.
Not: A future camera/Jetson requirement does not mean Oğuzhan selected, ordered or received that hardware.
