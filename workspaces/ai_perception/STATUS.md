# Status - AI / Perception

Son güncelleme: 2026-12-24

- Ana sorumlular: Mustafa İlker Çınar + Baran Azabağaoğlu
- Genel durum: IN_PROGRESS. Hat I (İlker): yazılım takvimine göre W05'te; tespit, renkli bulut, tespit konumu ve hareket halinde ölçüm simde tamam (I0–I11, I14, I15); model dağıtımı (I13) ve W08/W09 canlı zinciri tamamlandı. Hat B (Baran): B1 (PR #11) ve B3 (PR #19) merge edildi; B4 `/perception/ground_anomalies` ROS 2 node'u tamamlandı ve PR açılmaya hazır.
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
  - AI-FINETUNE-002 (I8): `dataset_v0.2` ile fine-tune (`EXP_AI_008`); önceden sabitlenmiş üç kriter geçti (v0.2 test AP 0.607→0.681, backpack AP 0.392→0.712, backpack recall@0.5 0.18→0.90; v0.1 test AP 0.404→0.391); bedeli simde araç precision düşüşü. I9'dan beri node'un varsayılan modeli.
  - AI-LOCALIZE-001 (I10): tespit + LiDAR ile 3B konum (`EXP_FUSION_002`, yatay hata medyan 0.154 m), PR #27. Yayın için ADR önerisi HANDOFF'ta.
  - AI-GSSAMPLE-001 (I11): Ground Station örnek paketi `ai/samples/ground_station_v0.1`, PR #28.
  - AI-PROBE-001: oyuncak köpek modeli 228/228 karede `person` (keşif), PR #29.
  - AI-MODELDIST-001 (I13): `ai/tools/fetch_models.sh` + `ai/models/README.md`, PR #30; Release yüklemesi Oğuzhan onayında.
  - AI-W10-FREEZE-001 (I19): W10 dondurması `develop` `3fc827e` (`docs/06_ai_perception/W10_FREEZE.md`): model kartı + sha256, veri sürümleri, kontroller, demo komutları, rapor.
  - AI-NATTERRAIN-001 (I21): `EXP_AI_012` doğal arazide kişi %100; çanta tepeler/orman tek pozda %0; ormanda ağaç gövdesi alarmları (PR #70).
  - AI-DATASET-003 (I22): `dataset_v0.3` doğal arazi (1500 render) ve `EXP_AI_013` yeniden eğitim **olumsuz** (kural 1, 2, 5 kaldı; kamyon yanlış alarmı arttı): dağıtılmış model kalır. Dağıtılmış model doğal arazi testinde çantaların %83'ünü buluyor.
  - AI-MOTION-001 (I14): `EXP_FUSION_003` hareket halinde; düz sürüş 0.27/0.54 m/s'de tespit, konum ve renklendirme statikle aynı (21 hedefin 20'si), PR #31.
  - AI-TURNING-001 (I15): `EXP_FUSION_004` dönüşte renklendirme %99.5 (ölçüldü, geçti); sayılan 18 yanlış alarmın hepsi kenarda yarım görünen gerçek nesne (tanım hatası, F1 kaldı); test kararsızlığının kök sebebi (DDS grafında kalan uç nokta) bulunup giderildi.
  - AI-GROUND-001 (B1): Baran Azabağaoğlu Hat B'yi açtı. `ground_anomaly_dataset_v0.1` spesifikasyonu, veri şeması, hedef tipleri, metrik tanımları, `build_ground_anomaly_dataset.py` ve `validate_ground_dataset.py` tamamlandı. PR #11 develop dalına merge edildi (`90ec6a8`).
  - AI-GROUND-002 (B3): Baran Azabağaoğlu Hat B deterministik filtreleme ve uzamsal-zamansal kümeleme baseline'ını (`EXP_GROUND_001`) tamamladı; PR #19 `e57a72e` ile `develop`a merge edildi.
  - AI-GROUND-003 (B4): Ayrı `rover_ground_anomaly` paketi içinde paylaşılan `ground_clustering` modülü (`IncrementalAnomalyTracker`), `/sensors/ground_detector/reading` → `/perception/ground_anomalies` ROS 2 düğümü (`ground_anomaly_node.py`, `spin_thread=True` + gecikmeli TF kuyruğu), `ground_anomalies.launch.py`, `ground_anomaly_node.yaml`, birim/gecikmeli-TF sözleşme testleri tamamlandı; PR #47 review maddeleri çözüldü.
  - AI-GROUND-004 (`EXP_GROUND_002`): Komşu tarama şeridi küme birleştirme (`merge_radius_m = 0.55 m`, yalnız `val`'de seçildi) `IncrementalAnomalyTracker` ve `SpatialTemporalClusterer`'a eklendi. Test splitinde `duplicate_cluster_ratio`: `0.5789 → 0.0000`, ekrandaki işaret/hedef: `1.74 → 1.08` (41 işaret), Operator Screen Precision: `0.5758 → 0.8780`, CLE ortalama: `13.2 cm → 7.5 cm`, Uncertainty Calibration: `1.0000` (Inert Recall `0.9474`, 36/38; 2 yakın çift tek keep-out altında birleşti). PR #79 açık.
  - AI-GROUND-005 (B6, `EXP_GROUND_003`): Saf NumPy L2 lojistik regresyon nuisance sınıflandırıcısı (`ground_classifier.py`) yalnız `train` üzerinde eğitilip `val`'de eşik seçilerek (`0.20`) kör `test` üzerinde ölçüldü: Test Inert Precision `0.8780 → 0.9231`, Inert F1 `0.9114 → 0.9351`, Operator Screen Precision `0.9231` (39 işaret / 1.03 hedef), Recall `0.9474` (sıfır ek kayıp), Nuisance Trigger Rate `0.80 → 0.60` (Val `0.00`, 0/3). Ham kanıt silinmez, güvenli beyanı üretilmez.
- Devam eden: 
  - Hat B: Baran Azabağaoğlu B4 PR'ının `develop`a merge edilmesi ve Jammy/Humble konteynerinde B5 Gazebo canlı dedektör/R14 keep-out testi.
  - Hat I: Oğuzhan'dan model Release onayı ve bringup/R11 kararı; Zeynep'ten C2 ve örnek paket geri bildirimi.
- Sıradaki: 
  - Baran: B4 PR merge sonrası B5 Gazebo canlı sentetik dedektör ve R14 keep-out testi (`colcon test` + Gazebo).
  - İlker: W09 metrik raporu taslağı (EXP_AI + EXP_FUSION); W07/W08 entegrasyon desteği; isteğe bağlı I12 hayvan sınıfları.
- Engeller: Camera/Jetson/ground-detector exact models, visual/anomaly label policy, physical signal behavior and actual JetPack stack TBD. Current AI work uses public/synthetic/Gazebo/replay/inert data plus laptop tooling.
- Son doğrulama (Hat I): 2026-11-25 `rover_perception` testleri 12 taze derlemede 33/33; `validate_repository.py`, `validate_person_history.py`.
- Son doğrulama (Hat B): 2026-11-27 `test_ground_clustering.py` (3/3), `py_compile`, `eval_ground_anomaly_baseline.py --split val`, `validate_repository.py` (115 JSON, 52 YAML, 16 XML, 524 link), `validate_person_history.py` ve `validate_hardware_state.py` tam geçti; ROS 2 Humble konteyner `colcon` koşusu henüz yapılmadı.

Not: 2026-10-16 sonrası aktif AI/Perception owners İlker + Baran'dır. 2026-10-14 geçici rol kaydı superseded edilmiştir.
Not: A future camera/Jetson requirement does not mean Oğuzhan selected, ordered or received that hardware.
