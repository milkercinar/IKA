# Handoff - AI / Perception

## Açık Teslimler

### 2026-10-21 - `ika-dev-ai` imajı yeniden build edilmeli (pycocotools + yeni taban imaj)

- Status: OPEN
- Gönderen: Mustafa İlker Çınar (AI-BASELINE-001; Mustafa İlker Çınar ile)
- Beklenen alıcı: Baran Azabağaoğlu
- Görev sahibi: Mustafa İlker Çınar
- İstenen eylem veya karar: Bu değişiklik `develop`a girince `docker compose --env-file .env -f docker/docker-compose.yml --profile ai build ai` ile imajı yeniden build etmek. `pycocotools==2.0.11` ayrı katmanda eklendi. Not: Docker Hub `ros:humble-ros-base-jammy` 2026-10-21'de yeni digest'e geçti; bu yüzden build tam (≈25-40 dk) yeniden yapılabilir.
- İlgili model/dataset/config/interface: `docker/Dockerfile.ai`.
- Mevcut doğrulama: İlker'in laptop'ında yeni imajda numpy 1.26.4, cv2 4.5.4, torch 2.14.1+cu130 CUDA, cv_bridge, vision_msgs, onnx/onnxruntime 1.23.2, pycocotools 2.0.11 geçti.
- Kabul ölçütü: Baran'ın makinesinde aynı import kontrolü geçer ve kaydına yazılır.
- Sonraki adım: Baran rebuild sonrası sonucu bildirir.

### 2026-10-21 - Öneri: Docker taban imajlarını digest ile sabitlemek

- Status: OPEN (öneri; karar Rover Core/ortak)
- Gönderen: AI/Perception (Mustafa İlker Çınar; ekip ile)
- Beklenen alıcı: Oğuzhan Elmas
- Görev sahibi: Oğuzhan Elmas (karar)
- İstenen eylem veya karar: `ros:humble-ros-base-jammy` etiketi 2026-10-21'de sessizce yeni digest'e (`sha256:566b87e6dfc4…`) geçti; AI imajı önbelleksiz yeniden build oldu ve apt paketleri değişti (ör. `ros-humble-cv-bridge 3.2.1-1jammy.20260907.220118`). `Dockerfile.ai/.ros/.sim` taban imajlarının `@sha256:` ile sabitlenmesi ekip makinelerinde aynı imajı garanti eder. AI kendi başına `Dockerfile.ros/.sim`'i değiştirmedi.
- İlgili model/dataset/config/interface: `docker/Dockerfile.ai`, `docker/Dockerfile.ros`, `docker/Dockerfile.sim`.
- Mevcut doğrulama: Yalnız gözlem; sabitleme uygulanmadı.
- Kabul ölçütü: Oğuzhan sabitlemeyi kabul/ret eder ve kararı kaydeder.
- Sonraki adım: Oğuzhan değerlendirir.

### 2026-10-21 - `dataset_v0.1` görsel sınıf listesi -> Ground Station

- Status: OPEN
- Gönderen: Mustafa İlker Çınar (AI-DATASET-001; Mustafa İlker Çınar ile hazırlandı)
- Beklenen alıcı: Zeynep Çakır
- Görev sahibi: Mustafa İlker Çınar
- İstenen eylem veya karar: `perception/detections` JSON'undaki `class_id` değerleri için UI etiket/legend hazırlığı. `dataset_v0.1` sınıfları: `person`, `car`, `truck`, `backpack` (inert işaret nesnesi). `source.dataset_version` = `dataset_v0.1`. Schema değişmedi; `class_id` serbest string kalır, UI bilinmeyen sınıfı da göstermelidir.
- İlgili model/dataset/config/interface: `ai/datasets/dataset_v0.1/metadata/classes.yaml`; `interfaces/schemas/perception_detections.schema.json` 1.0.0.
- Mevcut doğrulama: Dataset validator geçti; henüz model veya ROS çıktısı yok (`model_version` TBD).
- Kabul ölçütü: Zeynep listeyi aldığını Ground Station kayıtlarına yazar; Fake Rover detection senaryoları bu sınıf adlarını kullanabilir.
- Sonraki adım: Dataset `develop`a ulaşınca Zeynep'e haber verilir.

### 2026-10-21 - AI/Perception iş bölümü onayı

- Status: OPEN
- Gönderen: Mustafa İlker Çınar (Mustafa İlker Çınar ile hazırlandı)
- Beklenen alıcı: Baran Azabağaoğlu
- Görev sahibi: Mustafa İlker Çınar (öneri), Baran Azabağaoğlu (onay)
- İstenen eylem veya karar: `README.md` içindeki eşit iş bölümünü onaylamak veya değişiklik önermek: İlker görsel hat (`dataset_v0.1` -> `/perception/detections`), Baran zemin anomalisi hattı (`ground_anomaly_dataset_v0.1` -> `/perception/ground_anomalies`, B1-B6).
- İlgili model/dataset/config/interface: `GROUND_ANOMALY_PIPELINE.md`, `DATASET_STANDARD.md`, current ROS contract 1.3.0 (ground-anomaly fields unchanged; front-camera colorization added separately).
- Mevcut doğrulama: Yalnız planlama; Baran'ın kabulü yok. Baran'ın kişisel günlüğüne kayıt yazılmadı.
- Kabul ölçütü: Baran kabulünü bu kayda veya kendi ilk B görevinin kayıtlarına yazar; `ACTIVE_TASK.md` Hat B sahibi doldurulur.
- Sonraki adım: Baran oturum başında bu kaydı okur ve B1'i açar.

### 2026-10-21 - Offline test-fixture okuma üreteci ile R3 sentetik dedektör hizalaması

- Status: OPEN (B2 başladığında aktifleşir)
- Gönderen: AI/Perception (Hat B)
- Beklenen alıcı: Oğuzhan Elmas (Rover Core, R3)
- Görev sahibi: Baran Azabağaoğlu (onaylarsa)
- İstenen eylem veya karar: AI tarafı yalnız birim testler için seed'li, dosya üreten bir `GroundDetectorReading` fixture üreteci yazacak. Canonical topic'e yayın yapmaz ve Gazebo sentetik dedektörün yerine geçmez. Oğuzhan'dan istenen: R3 tasarımında hedef etki alanı, gürültü/dropout ve sağlık/kalite parametrelerinin aynı adlandırmayla paylaşılması; iki sentetik modelin ayrışmaması.
- İlgili model/dataset/config/interface: `rover_interfaces/msg/GroundDetectorReading`, `SYNTHETIC_GROUND_DETECTOR.md`.
- Mevcut doğrulama: Yok.
- Kabul ölçütü: Parametre adları/anlamları R3 config'i ile eşleşiyor; R3 geldikten sonra fixture sonuçları Gazebo kaynağıyla karşılaştırılıyor.
- Sonraki adım: B2 açıldığında Baran parametre taslağını bu kayda ekler.


### 2026-10-16 - Ground-anomaly evidence pipeline

- Status: OPEN_WAITING_TASK_OWNER (2026-10-21: Baran'a önerildi; onay bekleniyor)
- Gönderen: Shared mine-aware architecture
- Beklenen alıcı: Mustafa İlker Çınar veya Baran Azabağaoğlu (actual task owner must be named)
- İstenen çıktı: `ground_anomaly_dataset_v0.1`, deterministic normalized-reading baseline, clustering/uncertainty metrics and exact `/perception/ground_anomalies` output.
- Girdi: Oğuzhan's synthetic `/sensors/ground_detector/reading` + TF/localization; real detector is absent.
- Kabul ölçütü: Evidence preserved, no safe/confirmed-mine claim, contract tests + `EXP_GROUND_###` record, handoff to Rover Core/Gateway.
- Sonraki adım: Team assigns one actual owner and opens `feature/ai-ground-anomaly-*`.


## Kayıt Şablonu

- Status: OPEN / ACCEPTED / CLOSED / BLOCKED
- Gönderen:
- Beklenen alıcı:
- Görev sahibi:
- İstenen eylem veya karar:
- İlgili model/dataset/config/interface:
- Mevcut doğrulama:
- Kabul ölçütü:
- Sonraki adım:

## Kapanan Teslimler

Henüz kayıt yok.
