# Handoff - AI / Perception

## Açık Teslimler

### 2026-11-25 - Ground Station ortak örnek paketi `ai/samples/ground_station_v0.1` (W07 hazırlığı)

- Status: OPEN (bilgi + geri bildirim)
- Gönderen: Mustafa İlker Çınar (AI-GSSAMPLE-001 / MVP I11; Mustafa İlker Çınar ile)
- Beklenen alıcı: Zeynep Çakır (TURAN Ground); bilgi: Oğuzhan Elmas (R11 Gateway tespit eşlemesi, R15 renkli bulut entegrasyonu)
- Görev sahibi: Mustafa İlker Çınar (paket), Zeynep Çakır (gösterim)
- İstenen eylem veya karar: Gazebo açmadan geliştirme için simülasyon etiketli örnek: `detections.jsonl` (131 MQTT `perception/detections` 1.0.0 payload'ı, şemaya birebir uygun), `colorized_scan.ply` ve `colorized_map.ply` (`map`, metre, REP-103; binary PLY x,y,z float32 + red,green,blue uchar), `manifest.json` (sha256, sürümler, `simulated: true`), `preview_map.jpg`. Zeynep'ten: (1) PLY düzeni 3B görüntüleyicisine uygun mu, (2) tespitlerde eksik bilgi var mı (konum/mesafe önerisi ayrı HANDOFF'ta). Oğuzhan için: payload'lar R11 eşlemesi için referans; ham bulut MQTT'ye girmez, 3B aktarım TBD.
- İlgili model/dataset/config/interface: `ai/samples/ground_station_v0.1/README.md`; `ai/tools/{export_ground_station_sample.py,record_ground_station_sample.sh,validate_ground_station_sample.py,ground_station_sample.py}`; `interfaces/schemas/perception_detections.schema.json` 1.0.0.
- Mevcut doğrulama: `validate_ground_station_sample.py` geçti (131 payload şema, sha256, PLY sayıları); paket içinde bilerek bırakılmış tek bir gerçek yanlış alarm (`truck` 0.51) README'de belirtildi.
- Kabul ölçütü: Zeynep paketi açıp geri bildirim verir; gerekli biçim değişikliği kayda geçer.
- Sonraki adım: W07'de (7–13 Ara) Zeynep'in ekranında gösterim denemesi.

### 2026-11-25 - Öneri: tespitlere 3B konum/mesafe (ADR ve şema kararı)

- Status: OPEN (öneri + karar)
- Gönderen: Mustafa İlker Çınar (AI-LOCALIZE-001 / MVP I10; Mustafa İlker Çınar ile)
- Beklenen alıcı: Oğuzhan Elmas (ROS contract, Gateway; ADR), Zeynep Çakır (Ground Station gösterimi)
- Görev sahibi: Mustafa İlker Çınar (konum hesabı), Oğuzhan Elmas (sözleşme/Gateway), Zeynep Çakır (UI)
- İstenen eylem veya karar: `EXP_FUSION_002` gösterdi ki kamera tespiti + LiDAR ile nesnenin konumu ve mesafesi simde yaklaşık 0.15 m içinde bulunuyor (283/283 tespit destekli; sabit ön-yüzey sapması). Bugün ne ROS contract'ında ne MQTT `perception/detections` 1.0.0 şemasında konum/mesafe alanı var; bu yüzden hiçbir şey yayınlanmıyor. Karar istenen: (a) gerek var mı (ör. operatöre "insan, 6.6 m önde"); (b) varsa yol: MQTT şemasına isteğe bağlı `range_m` ve `position_m` (`base_link` veya `map`, frame adı alanla birlikte) mı, yoksa ROS tarafında ayrı bir 3B tespit topic'i mi (ikisi de ADR ve contract/şema/örnek/test revizyonu ister). Konum hesabı hazır: `ros2_ws/src/rover_perception/rover_perception/localize.py`.
- İlgili model/dataset/config/interface: `interfaces/schemas/perception_detections.schema.json` 1.0.0; `compatibility/topic_contract.yaml` (`detections`); `ai/experiments/EXP_FUSION_002/`.
- Mevcut doğrulama: `EXP_FUSION_002` (Gazebo, statik rover, 5 düzen, kişi 3.5–10.3 m, çanta 2.6–6.8 m): destek %100, yatay hata medyan 0.154 m / p95 0.175 m, mesafe hatası medyan 0.151 m.
- Kabul ölçütü: Oğuzhan ve Zeynep "gerek yok" ya da seçilen yol + ADR kararı.
- Sonraki adım: R11 (tespitlerin Gateway bağlantısı) öncesinde karar.

### 2026-11-07 - `background_mineralized_pocket` metrik rolü yazılmadan `ground_anomaly_dataset_v0.1` merge edildi

- Status: OPEN (karar)
- Gönderen: Mustafa İlker Çınar (PR #11 reviewer; Mustafa İlker Çınar ile)
- Beklenen alıcı: Baran Azabağaoğlu (Hat B)
- Görev sahibi: Baran Azabağaoğlu
- İstenen eylem veya karar: PR #11 2026-11-04 "CHANGES_REQUESTED" review'u açıkken merge edildi (`90ec6a8`). İstenen iki madde yapılmadı: (1) `background_mineralized_pocket` hedef tipinin recall'a dahil mi yoksa ayrı raporlanan yanlış-alarm kaynağı mı olduğu `metrics_definition.yaml`'da yazılmadı (yalnız `target_types.yaml`'da tip olarak var); (2) PR açıklaması şablonu "TBD" kaldı. Dataset artık değiştirilemez; karar B3 (`EXP_GROUND_001`) metrik tanımında açıkça yazılmalı veya gerekiyorsa yeni dataset sürümünde. Öneri (İlker'in review'u): yanlış-alarm kaynağı olarak ayrı raporlanmalı.
- İlgili model/dataset/config/interface: `ai/datasets/ground_anomaly_dataset_v0.1/metadata/{metrics_definition,target_types}.yaml`.
- Mevcut doğrulama: 2026-11-07 `origin/develop`ta `mineralized` yalnız `target_types.yaml:39`'da; PR #11 açıklamasında 3 "TBD".
- Kabul ölçütü: B3 deney kaydı veya metrik tanımı bu hedefin nasıl sayıldığını açıkça yazar.
- Sonraki adım: Baran karar verir.

### 2026-11-07 - Sim GUI dokümanındaki iki komut çalışmıyor (`--symlink-install`, `xhost +SI:`)

- Status: OPEN (bilgi + küçük düzeltme önerisi)
- Gönderen: Mustafa İlker Çınar (AI-LEARN-001; Mustafa İlker Çınar ile)
- Beklenen alıcı: Oğuzhan Elmas (`rover_vehicle`, `rover_simulation`, sim dokümanları)
- Görev sahibi: Oğuzhan Elmas
- İstenen eylem veya karar: (1) `ros2_ws/src/rover_vehicle/scripts/rover_vehicle_node.py` ve `ros2_ws/src/rover_simulation/scripts/synthetic_ground_detector.py` Git'te `100644` (çalıştırma izni yok). `docs/08_simulation_gazebo/setup_and_usage.md` ve `docs/11_testing/SIM_MANUAL_CHECKLIST.md` `colcon build --symlink-install` öneriyor; symlink kurulumda izin kaynaktan geldiği için `ros2 launch rover_bringup sim.launch.py` "executable 'rover_vehicle_node.py' not found" ile düşüyor (2026-11-07, İlker'in laptopu). Düz `colcon build` çalışıyor (`install(PROGRAMS)` izni veriyor). Öneri: iki dosyaya `git update-index --chmod=+x` veya dokümanda düz build. (2) `docs/04_software/DOCKER_AND_DEVCONTAINER.md` `xhost +SI:localuser:$(id -un)` diyor; bu host'taki xhost "unknown address family" ile reddediyor, küçük harf `xhost +si:localuser:$(id -un)` çalışıyor. Dosyalar Rover Core'a ait olduğu için değiştirilmedi.
- İlgili model/dataset/config/interface: yukarıdaki dosyalar.
- Mevcut doğrulama: 2026-11-07 aynı makinede hata ve düz build + küçük harf `xhost` ile çalışan GUI (Gazebo + RViz) gözlendi.
- Kabul ölçütü: Dokümandaki komutlar temiz bir checkout'ta çalışıyor.
- Sonraki adım: Oğuzhan düzeltir veya farklı yöntem önerir.

### 2026-11-07 - `/perception/lidar/colorized_points` nokta alanları ve yayın politikası (I6)

- Status: OPEN (bilgi + itiraz penceresi; uygulama I6'da sürüyor)
- Gönderen: Mustafa İlker Çınar (AI-COLORIZE-001 / MVP I6; Mustafa İlker Çınar ile)
- Beklenen alıcı: Zeynep Çakır (3B görüntüleyici / TURAN Ground), Oğuzhan Elmas (haritalama, TF, 3B taşıma)
- Görev sahibi: Mustafa İlker Çınar (üretici node)
- İstenen eylem veya karar: Contract 1.4.0 bu topic için ad/tip/frame/QoS'u sabitliyor (`sensor_msgs/msg/PointCloud2`, `map`, `sensor_stream`) ama nokta alanlarını tanımlamıyor. İlker'in kararı (2026-11-07): her LiDAR taraması için **yalnız ön kamerada görünen ve renklendirilebilen noktalar** yayınlanır; alanlar `x,y,z` (float32, `map` çerçevesinde) ve `rgb` (float32 içine paketlenmiş `0x00RRGGBB`, PCL `PointXYZRGB` düzeni). Görüş alanı dışındaki, örtülen veya renklendirilemeyen noktalar mesajda **yer almaz**; tam geometri `/mapping/points`'tedir, bu topic onun üstüne renk katmanıdır. Geçerli kamera karesi (zaman farkı sınırı), `camera_info` veya TF yoksa o tarama **yayınlanmaz** ve node sayacında görünür. Contract'taki "out-of-FOV points may remain uncolored" ifadesi "renksiz noktalar dahil" diye okunduysa lütfen I6 bitmeden itiraz edin; değişiklik o aşamada ucuzdur. Contract dosyası değiştirilmedi.
- İlgili model/dataset/config/interface: `compatibility/topic_contract.yaml` `colorized_points`; `ros2_ws/src/rover_perception` (yeni renklendirme node'u, I6).
- Mevcut doğrulama: Uygulandı (I6, 2026-11-07): `perception_colorizer` Gazebo'da `map` çerçevesinde ~32 bin renkli nokta/tarama yayınlıyor; düzen node README'sinde; örnek görünüm `ai/experiments/EXP_FUSION_001/colorized_scan_view.jpg`; ölçümler `EXP_FUSION_001`.
- Kabul ölçütü: Zeynep ve Oğuzhan alan düzenini kabul eder ya da alternatif önerir; kabul edilen düzen node README'sinde belgelenir.
- Sonraki adım: I6 PR'ında örnek mesaj ve RViz görüntüsü paylaşılır.

### 2026-11-04 - Gateway için tespit sürüm meta verisi (`model_version`, `dataset_version`)

- Status: OPEN (karar ve Gateway uygulaması Rover Core'da)
- Gönderen: Mustafa İlker Çınar (AI-DETNODE-001 / MVP I4; Mustafa İlker Çınar ile)
- Beklenen alıcı: Oğuzhan Elmas (`rover_gateway`, MVP R9/R11)
- Görev sahibi: Mustafa İlker Çınar (node tarafı), Oğuzhan Elmas (Gateway tarafı)
- İstenen eylem veya karar: `interfaces/schemas/perception_detections.schema.json` 1.0.0 `source.model_version` ve `source.dataset_version` istiyor, ama ROS `vision_msgs/Detection2DArray` bu alanları taşımıyor ve contract bu bilginin Gateway'e yolunu tanımlamıyor. Yeni topic/custom mesaj icat etmeden önerilen yol (node tarafı uygulandı): `/perception_detector` düğümünde salt-okunur ROS parametreleri `model_version`, `dataset_version`, `model_sha256`. Gateway bunları başlangıçta (ve node yeniden başlarsa) parametre servisiyle okur; alternatif olarak Gateway kendi config'inden alabilir. Karar ve ADR gerekip gerekmediği Oğuzhan'da.
- İlgili model/dataset/config/interface: `ros2_ws/src/rover_perception/scripts/detection_node.py`; değerler 2026-11-07'den (I9) beri model kartından (`ai/models/*.yaml`). Varsayılan şu an `rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2` / `dataset_v0.2+dataset_v0.1`; geri dönüş `model:=zeroshot` -> `rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1` / `dataset_v0.1`. Gateway değerleri sabit kodlamamalı, parametreden okumalı.
- Mevcut doğrulama: `ros2 param get /perception_detector model_version|dataset_version|model_sha256` doğru değerleri veriyor; parametreler salt-okunur (test).
- Kabul ölçütü: Gateway MQTT `perception/detections` payload'ında `source.model_version`/`dataset_version` dolu ve schema-valid; yol kayda geçmiş.
- Sonraki adım: Oğuzhan yolu onaylar veya alternatif önerir.

### 2026-11-04 - `ika-dev-ai` içinde setuptools tabanlı ROS Python build'leri başarısız

- Status: OPEN (bilgi + karar)
- Gönderen: Mustafa İlker Çınar (AI-DETNODE-001; Mustafa İlker Çınar ile)
- Beklenen alıcı: Baran Azabağaoğlu (bilgi), Oğuzhan Elmas (imaj/platform kararı)
- Görev sahibi: Mustafa İlker Çınar (`Dockerfile.ai` AI hattında)
- İstenen eylem veya karar: torch 2.14.1 pip ile `setuptools 84.2.1` getiriyor (`Requires-Dist: setuptools>=77.0.3`); Jammy `packaging` 21.3 ile `ament_python_install_package()` / setup.py build'leri `canonicalize_version() ... strip_trailing_zero` hatası veriyor. `setuptools<80` (77–79) da aynı hatayı veriyor; 59.6'ya dönmek torch gereksinimini ihlal ediyor. `rover_perception` bu yüzden modülü CMake ile kuruyor. Baran: B4'te Python ROS paketi build ederken aynı sorunla karşılaşırsan aynı CMake yolunu kullan. Kalıcı çözüm (ör. imajda `packaging` yükseltmek ve colcon/catkin ile test etmek) ayrı bir görev olarak değerlendirilmeli.
- İlgili model/dataset/config/interface: `docker/Dockerfile.ai`, `ros2_ws/src/rover_perception/CMakeLists.txt`.
- Mevcut doğrulama: Geçici container testleri (setuptools 84, 79.0.1, 59.6.0) ve CMake kurulumuyla başarılı build/test.
- Kabul ölçütü: Kalıcı imaj çözümü kararlaştırılır veya mevcut workaround kabul edilir.
- Sonraki adım: Oğuzhan/ekip değerlendirir.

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
- Güncelleme 2026-11-25 (I4–I9, I6 sonrası): `class_id` değerleri aynı dört dize (`person`, `car`, `truck`, `backpack`; `dataset_v0.2` de aynı). `/perception/detections` yayında; varsayılan model kartı `ai/models/rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml`: `source.model_version` = `rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2`, `source.dataset_version` = `dataset_v0.2+dataset_v0.1`, yayın eşiği 0.40 (`confidence` alt sınırı). Görsel önerisi: `backpack` "işaret nesnesi (zararsız)" olarak etiketlenmeli, tehlike/mayın sözcüğü kullanılmamalı. Renkli bulut alan düzeni ayrı HANDOFF'ta (2026-11-07).
- Kabul ölçütü: Zeynep listeyi aldığını Ground Station kayıtlarına yazar; Fake Rover detection senaryoları bu sınıf adlarını kullanabilir.
- Sonraki adım: İlker Zeynep'e iletir (dataset 2026-10-21'den beri `develop`ta); Zeynep onayı kaydedince MVP C2 DONE.

### 2026-10-21 - Offline test-fixture okuma üreteci ile R3 sentetik dedektör hizalaması

- Status: OPEN (B1/B2 ile koordinasyon halinde)
- Gönderen: AI/Perception (Hat B)
- Beklenen alıcı: Oğuzhan Elmas (Rover Core, R3)
- Görev sahibi: Baran Azabağaoğlu
- İstenen eylem veya karar: AI tarafı yalnız birim testler için seed'li, dosya üreten bir `GroundDetectorReading` fixture üreteci yazacak. Canonical topic'e yayın yapmaz ve Gazebo sentetik dedektörün yerine geçmez. Oğuzhan'dan istenen: R3 tasarımında hedef etki alanı, gürültü/dropout ve sağlık/kalite parametrelerinin aynı adlandırmayla paylaşılması; iki sentetik modelin ayrışmaması.
- İlgili model/dataset/config/interface: `rover_interfaces/msg/GroundDetectorReading`, `SYNTHETIC_GROUND_DETECTOR.md`.
- Mevcut doğrulama: B1 spesifikasyonu ve parametre taslağı hazırlanıyor.
- Kabul ölçütü: Parametre adları/anlamları R3 config'i ile eşleşiyor; R3 geldikten sonra fixture sonuçları Gazebo kaynağıyla karşılaştırılıyor.
- Sonraki adım: B1 spesifikasyonu tamamlandığında parametre seti Rover Core'a iletilir.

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

## Kapanan / Kabul Edilen Teslimler

### 2026-10-21 - AI/Perception iş bölümü onayı

- Status: ACCEPTED (2026-11-02)
- Gönderen: Mustafa İlker Çınar
- Alıcı: Baran Azabağaoğlu
- Görev sahibi: Baran Azabağaoğlu
- Karar: Baran Azabağaoğlu Hat B'yi (Zemin anomalisi hattı: `ground_anomaly_dataset_v0.1` -> `/perception/ground_anomalies`, B1-B6) onayladı ve B1 görevini başlattı.
- İlgili doküman: `README.md`, `GROUND_ANOMALY_PIPELINE.md`.

### 2026-10-16 - Ground-anomaly evidence pipeline

- Status: ACCEPTED (2026-11-02)
- Gönderen: Shared mine-aware architecture
- Alıcı / Görev sahibi: Baran Azabağaoğlu
- Sonuç: Baran görev sahipliğini üstlendi; `feature/ai-ground-anomaly-dataset` dalında B1 (`ground_anomaly_dataset_v0.1` spesifikasyonu ve offline fixture mimarisi) başlatıldı.
