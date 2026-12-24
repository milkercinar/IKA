# Handoff - AI / Perception

## Açık Teslimler


### 2026-12-24 - İstek: Ground Station'daki "Köpek" (`dog`) etiketini kaldır -> Zeynep

- Status: OPEN
- Gönderen: Mustafa İlker Çınar (AI-W10-FREEZE-001; Mustafa İlker Çınar ile)
- Beklenen alıcı: Zeynep Çakır
- Görev sahibi: Zeynep Çakır (`ground_station/`)
- İstenen eylem veya karar: İlker'in 2026-12-24 kararı: modele hayvan sınıfı eklenmeyecek (MVP I12 plandan çıkarıldı). Dondurulan model yalnız `person`, `car`, `truck`, `backpack` gönderir; `dog` hiç gelmeyecek. GS-DOG-LABEL-001 ile eklenen `dog → "Köpek"` (`animal` türü) eşlemesinin ve testinin kaldırılması isteniyor. Bilinmeyen bir sınıf gelirse mevcut "(tanımsız sınıf)" davranışı yeterli.
- İlgili model/dataset/config/interface: `ground_station/frontend/src/detections.ts` (`CLASS_INFO.dog`), `detections.test.ts` (GS-DOG-LABEL-001), `types.ts` yorum satırı; model kartı `ai/models/rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml` (`logit_index_to_class` dört sınıf). Şema değişmez.
- Mevcut doğrulama: W10 dondurmasında (`develop` `3fc827e`) TURAN Ground ekranında yalnız İnsan ve Sırt çantası görüldü (`docs/06_ai_perception/W10_FREEZE.md`).
- Kabul ölçütü: `dog` eşlemesi ve testi `develop`'tan kalkar; GS testleri geçer; Zeynep kaydına yazar.
- Sonraki adım: Zeynep kaldırır ve bu kaydı kapatır.

### 2026-12-03 - Bilgi: `lidar_scan_container` kapanışta ara sıra çöküyor (SIGSEGV), `test_sim_colorized_points` "exit cleanly" kalıyor

- Status: CLOSED (2026-12-14). Rover Core EXP_SHUTDOWN_001 ile düzeltti (`scan_container`: yürütücü önce yıkılıyor). İlker'in konteynerinde `develop` `8b6ed48` üzerinde 5/5 kapanış temiz (`_shared` HANDOFF 2026-12-04).
- Gönderen: Mustafa İlker Çınar (AI-PLATFORM-001 doğrulaması; Mustafa İlker Çınar ile)
- Beklenen alıcı: Oğuzhan Elmas (`rover_navigation`)
- Görev sahibi: Oğuzhan Elmas
- İstenen eylem veya karar: Güncel `develop` (`90d6be3` + PR #63) ile `--symlink-install` tam derlemede `rover_bringup/test/test_sim_colorized_points.py` çalıştırıldı.
  - Renklendirme kısmı her koşuda geçiyor.
  - `TestShutdown.test_processes_exit_cleanly` ara sıra kalıyor: `component_container-17 crashed` (exit −11), yani `lidar_scan_container` (`rover_navigation::LidarSelfFilter` + `pointcloud_to_laserscan`). Çöküş SIGINT sonrası kapanışta oluyor.
  - Bileşen bugün değişti (`44f038b`, `b882d6b`).
  - Ağ ayarından bağımsız: host ağında 2 koşunun 1'inde, bridge'de (PR #63 olmadan) 2/2. İlk tam koşuda da görüldü.
- İlgili model/dataset/config/interface: `ros2_ws/src/rover_navigation/launch/scan_projection.launch.py`, `LidarSelfFilter` bileşeni.
- Mevcut doğrulama: 5 koşu, 4'ünde çöküş; günlük `~/ika_data/full_check/test_sim_colorized_points.py.log` (İlker'in makinesi).
- Kabul ölçütü: Kapanış çöküşü giderilir ya da nedeni kayda geçer.
- Sonraki adım: Oğuzhan bakar.

### 2026-12-03 - AI konteyneri host ağında + algılama sim/real profil anahtarları -> Rover Core (P1/P2)

- Status: OPEN (kısmen). (1) host ağı yerli makinede doğrulandı ve `develop`'a birleştirildi (`f488d83`, 2026-12-15; ayrıntı ve `ROS_LOCALHOST_ONLY=1` sınırı: `_shared` HANDOFF 2026-12-15). (2) anahtar listesi ve (3) TBD kapısı P1 profil işini bekliyor.
- Gönderen: Mustafa İlker Çınar (AI-PLATFORM-001; Mustafa İlker Çınar ile)
- Beklenen alıcı: Oğuzhan Elmas (Docker/platform, P1/P2)
- Görev sahibi: Mustafa İlker Çınar (AI anahtarları), Oğuzhan Elmas (iskelet, doğrulayıcı)
- İstenen eylem veya karar:
  - (1) **Oğuzhan'ın isteği uygulandı.** `docker-compose.yml` `x-common`'a `network_mode: host` + `ipc: host` eklendi; böylece `ros`, `sim` ve `ai` servislerinin üçü de host ağında. RMW, `ROS_DOMAIN_ID` ve `CYCLONEDDS_URI` zaten ortaktı.
    - Yalnız `ai`'yı değil üçünü birden alma gerekçesi: Ubuntu 24.04 kullananlar (İlker) ROS'u `sim` konteynerinde koşuyor. `ai` host ağında, `sim` bridge'de kalırsa birbirlerini göremezler.
    - Lütfen native makinende `ai` konteyneri ↔ host ROS'u dene. İlker'in makinesinde native ROS yok.
  - (2) **Algılama sim/real anahtar listesi:** `docs/06_ai_perception/PLATFORM_PROFILE_KEYS.md`. Platforma bağlı anahtarlar:
    - `perception_detector`: `model_card_file`, `score_threshold`, `execution_provider` (yeni; bugün CPU sabit);
    - `perception_colorizer`: `max_time_offset_s`;
    - kamera iç/dış kalibrasyonu `config/calibration/*` ve `platform.yaml` üzerinden.
  - (3) **TBD kapısı önerisi.** Sözleşmede diagnostics topic'i yok. Bu yüzden düğüm açılır, yayın yapmaz, nedeni günlüğe yazar ve salt-okunur `profile_status` parametresine koyar. Uygun mu?
- İlgili model/dataset/config/interface: `docker/docker-compose.yml`, `ai/tools/demo_ground_station.sh`, `docs/06_ai_perception/PLATFORM_PROFILE_KEYS.md`, `docs/04_software/PLATFORM_PROFILES.md`.
- Mevcut doğrulama (2026-12-03, İlker'in makinesi, konteyner yolu):
  - `sim` ve `ai` host ağında: sim konteynerinden `perception_detector` ve `perception_colorizer` görülüyor; tespitler `person`/`backpack`.
  - `demo_ground_station.sh` host ağında: `127.0.0.1:5173` üzerinden `/api/rover`, person 0.948 / backpack 0.914, red 0.
  - `rover_perception` 33/33.
  - **A/B:** dedektör işlem süresi host ağında 353 ms, bridge'de 333 ms (fark yok). Kasım'a göre ~3× yavaşlama laptop CPU'sunun güncel simle doymasından (%97–98).
- Kabul ölçütü: Oğuzhan native makinede `ai` ↔ host ROS'u doğrular; anahtar listesi P1'e alınır.
- Sonraki adım: P1 iskeleti gelince AI değerleri `common/sim/real`'e taşınır ve TBD kapısı testlerle eklenir.

### 2026-11-27 - B4 `/perception/ground_anomalies` ROS 2 node'u hazır -> Rover Core (R14 stand-in geçişi)

- Status: OPEN
- Gönderen: Baran Azabağaoğlu (Hat B, `AI-GROUND-003`)
- Beklenen alıcı: Oğuzhan Elmas (Rover Core, R14 `rover_hazard` / `rover_survey`)
- Görev sahibi: Baran Azabağaoğlu (node), Oğuzhan Elmas (bringup/entegre kabul)
- İstenen eylem veya karar: Ayrı `rover_ground_anomaly` paketinde (`ros2_ws/src/rover_ground_anomaly/`) yer alan `ground_anomaly_node.py` (`launch/ground_anomalies.launch.py`, `config/ground_anomaly_node.yaml`) `/sensors/ground_detector/reading` dinleyip TF2 (`map <- ground_detector_link`, `spin_thread=True` + gecikmeli TF kuyruğu) ile `/perception/ground_anomalies` (`GroundAnomalyArray`) yayınlar. `rover_survey/anomaly.py` içindeki geçici `anomaly_baseline` stand-in'inin kapatılıp B4 düğümünün R14 keep-out zincirine bağlanması için Jammy/Humble konteynerinde `colcon build/test` ve B5 Gazebo canlı denemesi beklenmektedir.
- İlgili model/dataset/config/interface: `ros2_ws/src/rover_ground_anomaly/scripts/ground_anomaly_node.py`, `ros2_ws/src/rover_ground_anomaly/rover_ground_anomaly/ground_clustering.py`, `ros2_ws/src/rover_ground_anomaly/launch/ground_anomalies.launch.py`, `ros2_ws/src/rover_survey/rover_survey/anomaly.py`, `compatibility/topic_contract.yaml`.
- Mevcut doğrulama: `test_ground_clustering.py` (3/3), `py_compile`, `eval_ground_anomaly_baseline.py --split val`, `validate_repository.py`, `validate_person_history.py` geçti; ROS 2 Humble konteyner (`test_ground_anomaly_node.py` + gecikmeli TF testi, `colcon test`) ve canlı Gazebo doğrulaması tekrarlanacak.
- Kabul ölçütü: Gazebo'da `anomaly_baseline:=false` + `ros2 launch rover_ground_anomaly ground_anomalies.launch.py use_sim_time:=true` ile R14 `hazard_zone_manager` keep-out üretir. `duplicate_cluster_ratio <= 0.10` hedefi, `EXP_GROUND_001` offline gözleminden sonra ancak B5 canlı Gazebo ölçümünden **önce** (ön-kayıtlı hedef olarak) belirlenmiştir.
- Sonraki adım: PR #47 review onayı ve merge sonrası Jammy/Humble konteynerinde B5 canlı Gazebo testi.

### 2026-11-25 - Algılama nodları rover akışında çalışmıyor: başlatma, model dosyası ve imaj kararı (R11/R15 öncesi)

- Status: CLOSED (2026-11-26; İlker tarafı uygulandı ve doğrulandı)
- İlker uygulaması (2026-11-26, AI-BRINGUP-001; Mustafa İlker Çınar ile):
  - **Ön sürüm yayınlandı:** [`ai-models-v1`](https://github.com/oguzhanelmas0/IKA/releases/tag/ai-models-v1). Pre-release; `develop` `694b17c` üzerinde etiketli; yalnız iki ONNX dosyası; başlık "model dosyaları, yazılım sürümü değil".
  - **İndirme doğrulandı:** boş bir köke `fetch_models.sh all` ile iki dosya indi, sha256 kartlarla aynı (39 s).
  - **Dokümanlar:** `ai/models/README.md`, `fetch_models.sh`, `demo_perception.sh` ve `rover_perception/README.md` `detections:=true` / `colorized_points:=true` ile güncellendi.
  - **Sim imajı** yeniden derlendi (`3364dccd86d3`, onnxruntime 1.23.2, numpy 1.26.4).
  - **`test_sim_detections.py` İlker'in makinesinde geçti, "her şey var" durumunda:** "onnxruntime True, model True; expect detector True"; `/perception_detector` açıldı; `/perception/detections` `camera_front_optical_frame`'de yayınlandı.
- Gönderen: Mustafa İlker Çınar (AI-PROBE-001; Mustafa İlker Çınar ile)
- Beklenen alıcı: Oğuzhan Elmas (bringup, Docker imajları, R11/R15)
- Görev sahibi: Oğuzhan Elmas (bringup/imaj), Mustafa İlker Çınar (model kartı, ONNX, `rover_perception`)
- İstenen eylem veya karar: Bugün biri `ros2 launch rover_bringup sim.launch.py` ile simi açınca tespit (`/perception/detections`) ve renkli bulut (`/perception/lidar/colorized_points`) **yayınlanmıyor**, çünkü: (1) `rover_bringup` launch dosyaları `rover_perception`'ı başlatmıyor; (2) `onnxruntime` yalnız `docker/Dockerfile.ai`'da, `Dockerfile.sim`'de yok; (3) ONNX dosyaları (fine-tune 113 MB, sha256 model kartında) Git'te değil, yalnız İlker'in `$IKA_DATA_ROOT/experiments/EXP_AI_009/onnx/` altında; ortak indirme yeri yazılı değil. Karar istenen: (a) algılama nodları hangi konteynerde koşar (ayrı `ai` servisi mi, sim imajına `onnxruntime` mı); (b) `sim.launch.py`'ye isteğe bağlı `perception:=true` argümanı mı, ayrı launch mı; (c) model dağıtımı: paylaşılan sürücü/release asset + sha256 kontrolü (node zaten sha256 uyuşmazsa başlamıyor). İlker tarafı hazır: `detections.launch.py`, `colorized_points.launch.py`, `ai/tools/demo_perception.sh`. **Güncelleme (aynı gün, İlker onayıyla): model dağıtımı için `ai/tools/fetch_models.sh` eklendi** (kart sha256'sıyla doğrular; `--from KLASÖR` bugün çalışır). Öneri: repoda yalnız ONNX dosyalarını taşıyan bir **pre-release** `ai-models-v1` (GitHub Release eki; repo özel olduğu için yalnız ekip görür; `main`/sürüm politikasını değiştirmez). İlker bunu yüklemeden önce Oğuzhan'ın onayını bekliyor (repo sahibi). Alternatifler değerlendirildi: Git'e koymak olmaz (100 MB sınırı), Git LFS ücretsiz kotası ~9 indirmede dolar, Drive linki sürüm/doğrulama vermez. Takım arkadaşı adımları: `ai/models/README.md`.
- İlgili model/dataset/config/interface: `ai/tools/fetch_models.sh`, `ai/models/README.md`, `ros2_ws/src/rover_perception/launch/*`, `ai/models/*.yaml`, `docker/Dockerfile.{ai,sim}`, `ros2_ws/src/rover_bringup/launch/*`.
- Mevcut doğrulama: 2026-11-25 `origin/develop` `ea1ff68` üzerinde `git grep`: bringup'ta `rover_perception` yok; `onnxruntime` yalnız `Dockerfile.ai:17`; izlenen `.onnx` yok.
- Kabul ölçütü: Temiz bir checkout'ta yazılı tek bir yolla (model indirme + tek komut) sim + tespit + renkli bulut açılır.
- Sonraki adım: R11/R15'ten önce Oğuzhan seçer; İlker gerekli launch/README değişikliğini yapar.
- Rover Core yanıtı (2026-11-24, Oğuzhan onayı "tamam, önerdiğin gibi yapalım"; ADR "R11/R15 Algılama: Model Dağıtımı, Sim İmajında onnxruntime, `detections` Argümanı, R11 İş Bölümü"):
  - (c) Model dağıtımı: **onay.** `ai-models-v1` GitHub pre-release olarak açılabilir, yalnız ONNX dosyalarıyla. Koşullar:
    - etiket, eşleşen model kartlarını içeren bir `develop` commit'inde (`main`'de değil);
    - başlıkta "model dosyaları, yazılım sürümü değil";
    - "pre-release" işaretli.

    `GIT_WORKFLOW.md`'ye kural eklendi: `ai-models-*` terfi değildir. Yüklemeyi İlker yapar; `--from` yedek kalır.
  - (a) Konteyner: **sim imajı.** `Dockerfile.sim`'e `onnxruntime==1.23.2` (CPU, `Dockerfile.ai` ile aynı sabit) ve `numpy<2` eklendi; torch yok. `ai` servisi eğitim/değerlendirme için kalır. Jetson çıkarım imajı ayrı karar (H3).
  - (b) Başlatma: **`sim.launch.py detections:=true`** (varsayılan false; `detections_model:=finetuned|zeroshot`).
    - onnxruntime yoksa ya da kartın ONNX dosyası `$IKA_DATA_ROOT` altında yoksa düğüm başlamaz. Simülasyon açılır, günlük nedeni ve `bash ai/tools/fetch_models.sh` yolunu yazar.
    - Model tablosu senin `detections.launch.py`'nden okunur (kopya yok).
    - `--symlink-install` içe aktarma sorunu için renklendiricideki geçici `PYTHONPATH` satırı burada da kullanılıyor (kalıcı düzeltme hâlâ sende, 2026-11-23 handoff).
  - Senden beklenen:
    - `ai-models-v1`'i yüklemek;
    - `ai/models/README.md` ve `demo_perception.sh`'ta "bringup algılamayı açmıyor" cümlesini `detections:=true` ile güncellemek;
    - model dosyasıyla `sim.launch.py detections:=true` denemesini kendi makinende yapmak (Rover Core makinesinde ONNX dosyası yok, yalnız "dosya yok" yolu doğrulandı).

### 2026-11-25 - Gözlem: oyuncak köpek modeli `person` olarak tespit edildi (sınıf kapsamı riski)

- Status: CLOSED (2026-11-26, bilgi alındı)
- Kapanış: Zeynep'in GS-PERCEPTION-VIEW-001'i (PR #33):
  - skoru gösteriyor;
  - tek karelik tespiti "doğrulanıyor" diye bekletiyor (2/3 kuralı);
  - bilinmeyen sınıfı "(tanımsız sınıf)" olarak etiketliyor.

  Kalıcı çözüm MVP I12'de (İlker'in kararıyla).
- Güncelleme 2026-11-27 (AI-MANUALTEST-001): davranış sahneye bağlı. Aynı köpek, test insanının 1.5 m önüne konduğunda (insan ve çanta da sahnedeyken) köpek için hiçbir tespit çıkmadı; yalnız insan %94 ve çanta %90 göründü (3 Ground Station okuması). 25 Kasım'daki 228/228 `person` yalnız köpekli sahnedeydi. İkisi de keşif gözlemi, ön kayıtlı değil.
- Gönderen: Mustafa İlker Çınar (AI-PROBE-001; Mustafa İlker Çınar ile)
- Beklenen alıcı: Zeynep Çakır (UI'da `person` gösterimi), Oğuzhan Elmas (bilgi)
- Görev sahibi: Mustafa İlker Çınar
- İstenen eylem veya karar: Yok; bilgi. Canlı Gazebo'da ön kameranın 3.5 m önüne Fuel `GoogleResearch/Dog` (CC-BY 4.0; taranmış peluş oyuncak, ×3 ölçekle ~0.7 m) kondu, başka test nesnesi yokken fine-tune model (eşik 0.40) **228/228 karede bir `person`** yayınladı (en yüksek skor 0.60). Ağaç, kaya, kutu ve duvar aynı karelerde tespit üretmedi (EXP_AI_005 ile uyumlu). Model yalnız 4 sınıf bilir; bilmediği dik duran bir nesneyi en yakın sınıfa benzetebilir. UI'da `person` her zaman "insan kesin" anlamına gelmemeli; skor gösterimi önerilir. Gerçekçi köpek/hayvan modeliyle ölçülmedi; kalıcı çözüm I12 (hayvan sınıfları) veya negatif örneklerle yeniden eğitim. Araç hareketini etkilemez (engel kapısı LiDAR'a bağlı, tespite değil).
- İlgili model/dataset/config/interface: `ai/models/rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml`; görsel `people/mustafa_ilker_cinar/sunum_gorselleri/5_oyuncak_kopek_person_yanilgisi.jpg`.
- Mevcut doğrulama: Tek keşif koşusu (ön kayıtlı deney değil): yalnız köpek 30 s → 228 mesaj, 228 `person`; ardından kişi+çanta eklenince 20 s → 148 mesaj, `person` 148 (0.94), `backpack` 148 (0.90).
- Kabul ölçütü: I12 veya negatif örnek kararıyla ön kayıtlı deneyde ölçülür.
- Sonraki adım: İlker I12 kararını verir.

### 2026-11-25 - Ground Station ortak örnek paketi `ai/samples/ground_station_v0.1` (W07 hazırlığı)

- Status: CLOSED (2026-11-26)
- Kapanış: Zeynep paketi GS-PERCEPTION-VIEW-001'de (PR #33, `1f12c95`) kullandı.
  - `detections.jsonl`, Fake Rover `rover-mock-detections` ile MQTT'ye yeniden oynatılıyor; her mesaj şemayla doğrulanıyor.
  - PLY dosyaları Three.js `PLYLoader` ile 3B sekmesinde açıldı. Yani soru (1), "PLY düzeni uygun mu", evet.
  - Soru (2), "eksik bilgi": konum/mesafe, Oğuzhan'ın 2026-11-24 kararıyla R11'in temel eşlemesinden sonra konuşulacak (ayrı HANDOFF açık).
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
- Rover Core yanıtı (2026-11-24, Oğuzhan onayı; ADR "R11/R15 Algılama ...", madde 5): bu turda karar yok. Konum/mesafe şemaya ya da ayrı topic'e ancak ADR ile girer. R11'in temel tespit eşlemesi (şema 1.0.0) bittikten sonra Zeynep'le birlikte ele alınır.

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

- Status: CLOSED (Rover Core, 2026-11-24)
- Gönderen: Mustafa İlker Çınar (AI-LEARN-001; Mustafa İlker Çınar ile)
- Beklenen alıcı: Oğuzhan Elmas (`rover_vehicle`, `rover_simulation`, sim dokümanları)
- Görev sahibi: Oğuzhan Elmas
- İstenen eylem veya karar: (1) `ros2_ws/src/rover_vehicle/scripts/rover_vehicle_node.py` ve `ros2_ws/src/rover_simulation/scripts/synthetic_ground_detector.py` Git'te `100644` (çalıştırma izni yok). `docs/08_simulation_gazebo/setup_and_usage.md` ve `docs/11_testing/SIM_MANUAL_CHECKLIST.md` `colcon build --symlink-install` öneriyor; symlink kurulumda izin kaynaktan geldiği için `ros2 launch rover_bringup sim.launch.py` "executable 'rover_vehicle_node.py' not found" ile düşüyor (2026-11-07, İlker'in laptopu). Düz `colcon build` çalışıyor (`install(PROGRAMS)` izni veriyor). Öneri: iki dosyaya `git update-index --chmod=+x` veya dokümanda düz build. (2) `docs/04_software/DOCKER_AND_DEVCONTAINER.md` `xhost +SI:localuser:$(id -un)` diyor; bu host'taki xhost "unknown address family" ile reddediyor, küçük harf `xhost +si:localuser:$(id -un)` çalışıyor. Dosyalar Rover Core'a ait olduğu için değiştirilmedi.
- İlgili model/dataset/config/interface: yukarıdaki dosyalar.
- Mevcut doğrulama: 2026-11-07 aynı makinede hata ve düz build + küçük harf `xhost` ile çalışan GUI (Gazebo + RViz) gözlendi.
- Kabul ölçütü: Dokümandaki komutlar temiz bir checkout'ta çalışıyor.
- Sonraki adım: Oğuzhan düzeltir veya farklı yöntem önerir.
- Rover Core yanıtı (2026-11-24, Oğuzhan onayı):
  - (1) İki betik `develop`'ta 2026-11-07'den beri `100755` (`SHARED-AUTHORITY-030`, `_shared/WORKLOG.md`). `git ls-tree origin/develop` ile yeniden doğrulandı; `--symlink-install` dokümanı değişmedi.
  - (2) `DOCKER_AND_DEVCONTAINER.md` küçük harf `xhost +si:localuser:$(id -un)` / `-si:` olarak düzeltildi. Rover Core makinesinde küçük harfli biçim doğrulandı.

### 2026-11-07 - `/perception/lidar/colorized_points` nokta alanları ve yayın politikası (I6)

- Status: CLOSED (2026-11-26; itiraz gelmedi, iki tüketici bu düzeni kullanıyor: Rover Core R15 `EXP_COLOR_001` ve Zeynep'in 3B görünümü)
- Gönderen: Mustafa İlker Çınar (AI-COLORIZE-001 / MVP I6; Mustafa İlker Çınar ile)
- Beklenen alıcı: Zeynep Çakır (3B görüntüleyici / TURAN Ground), Oğuzhan Elmas (haritalama, TF, 3B taşıma)
- Görev sahibi: Mustafa İlker Çınar (üretici node)
- İstenen eylem veya karar: Contract 1.4.0 bu topic için ad/tip/frame/QoS'u sabitliyor (`sensor_msgs/msg/PointCloud2`, `map`, `sensor_stream`) ama nokta alanlarını tanımlamıyor. İlker'in kararı (2026-11-07): her LiDAR taraması için **yalnız ön kamerada görünen ve renklendirilebilen noktalar** yayınlanır; alanlar `x,y,z` (float32, `map` çerçevesinde) ve `rgb` (float32 içine paketlenmiş `0x00RRGGBB`, PCL `PointXYZRGB` düzeni). Görüş alanı dışındaki, örtülen veya renklendirilemeyen noktalar mesajda **yer almaz**; tam geometri `/mapping/points`'tedir, bu topic onun üstüne renk katmanıdır. Geçerli kamera karesi (zaman farkı sınırı), `camera_info` veya TF yoksa o tarama **yayınlanmaz** ve node sayacında görünür. Contract'taki "out-of-FOV points may remain uncolored" ifadesi "renksiz noktalar dahil" diye okunduysa lütfen I6 bitmeden itiraz edin; değişiklik o aşamada ucuzdur. Contract dosyası değiştirilmedi.
- İlgili model/dataset/config/interface: `compatibility/topic_contract.yaml` `colorized_points`; `ros2_ws/src/rover_perception` (yeni renklendirme node'u, I6).
- Mevcut doğrulama: Uygulandı (I6, 2026-11-07): `perception_colorizer` Gazebo'da `map` çerçevesinde ~32 bin renkli nokta/tarama yayınlıyor; düzen node README'sinde; örnek görünüm `ai/experiments/EXP_FUSION_001/colorized_scan_view.jpg`; ölçümler `EXP_FUSION_001`.
- Kabul ölçütü: Zeynep ve Oğuzhan alan düzenini kabul eder ya da alternatif önerir; kabul edilen düzen node README'sinde belgelenir.
- Sonraki adım: I6 PR'ında örnek mesaj ve RViz görüntüsü paylaşılır.

### 2026-11-04 - Gateway için tespit sürüm meta verisi (`model_version`, `dataset_version`)

- Status: OPEN (yol kabul edildi 2026-11-24; Gateway uygulaması R11'de)
- Gönderen: Mustafa İlker Çınar (AI-DETNODE-001 / MVP I4; Mustafa İlker Çınar ile)
- Beklenen alıcı: Oğuzhan Elmas (`rover_gateway`, MVP R9/R11)
- Görev sahibi: Mustafa İlker Çınar (node tarafı), Oğuzhan Elmas (Gateway tarafı)
- İstenen eylem veya karar: `interfaces/schemas/perception_detections.schema.json` 1.0.0 `source.model_version` ve `source.dataset_version` istiyor, ama ROS `vision_msgs/Detection2DArray` bu alanları taşımıyor ve contract bu bilginin Gateway'e yolunu tanımlamıyor. Yeni topic/custom mesaj icat etmeden önerilen yol (node tarafı uygulandı): `/perception_detector` düğümünde salt-okunur ROS parametreleri `model_version`, `dataset_version`, `model_sha256`. Gateway bunları başlangıçta (ve node yeniden başlarsa) parametre servisiyle okur; alternatif olarak Gateway kendi config'inden alabilir. Karar ve ADR gerekip gerekmediği Oğuzhan'da.
- İlgili model/dataset/config/interface: `ros2_ws/src/rover_perception/scripts/detection_node.py`; değerler 2026-11-07'den (I9) beri model kartından (`ai/models/*.yaml`). Varsayılan şu an `rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2` / `dataset_v0.2+dataset_v0.1`; geri dönüş `model:=zeroshot` -> `rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1` / `dataset_v0.1`. Gateway değerleri sabit kodlamamalı, parametreden okumalı.
- Mevcut doğrulama: `ros2 param get /perception_detector model_version|dataset_version|model_sha256` doğru değerleri veriyor; parametreler salt-okunur (test).
- Kabul ölçütü: Gateway MQTT `perception/detections` payload'ında `source.model_version`/`dataset_version` dolu ve schema-valid; yol kayda geçmiş.
- Sonraki adım: Oğuzhan yolu onaylar veya alternatif önerir.
- Rover Core yanıtı (2026-11-24, Oğuzhan onayı; ADR "R11/R15 Algılama ...", madde 4):
  - Önerdiğin yol kabul. Gateway `source.model_version`/`dataset_version`'ı `/perception_detector`'ın salt-okunur parametrelerinden okur; düğüm yeniden başlarsa yeniden okur ve sabit kodlamaz. ADR'de kayıtlı; sözleşme değişmez.
  - R11 iş bölümü:
    - Sen `vision_msgs/Detection2DArray` → `perception/detections` verisi için saf bir çeviri fonksiyonunu ve birim testlerini kendi dalında `rover_gateway`'e PR olarak yazarsın. Referans `ai/samples/ground_station_v0.1/detections.jsonl`, şema doğrulaması dahil. Örnek kalıp `rover_gateway/commands.py` `ground_anomalies_data`.
    - Oğuzhan inceler, Gateway'e bağlar (abonelik, hız sınırı, etkinlik) ve Gazebo uçtan uca testi yazar.
  - 3B konum/mesafe (I10) ayrı ADR; bu turda yok.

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

- Status: CLOSED (2026-11-26)
- Kapanış: Zeynep listeyi Ground Station koduna aldı. `ground_station/frontend/src/detections.ts` `CLASS_INFO`:
  - `person` → "İnsan", `backpack` → "İşaret nesnesi" (marker; tehlike dili yok);
  - araçlar ayrı tür;
  - bilinmeyen sınıf "(tanımsız sınıf)".
  - 2026-12-03 güncelleme (İlker'in isteği, GS-FAILURE-REASONS-001): `backpack` artık "Sırt çantası"; gerçek sahada gerçek bir çanta test nesnesi sanılmasın. Simülasyonda (Fake / Gazebo) yanında "(test işaret nesnesi)" yazar; fiziksel roverda yazmaz. Tür yine `marker` (renk aynı, tehlike dili yok).
  - 2026-12-17 güncelleme (GS-DOG-LABEL-001): Ground Station `dog` sınıfını "Köpek" olarak gösteriyor (kendi `animal` türü, pembe; tehlike dili yok). `class_id` şemada serbest metin, şema değişmiyor; model `dog` gönderdiği an ekranda etiketli görünür, GS tarafında ek iş yok.

  Kayıt: `workspaces/ground_station/WORKLOG.md` GS-PERCEPTION-VIEW-001 ("sınıf adları"). MVP C2 DONE.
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
