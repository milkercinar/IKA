# Handoff - Ortak Entegrasyon

## 2026-12-28 — TURAN günü Gazebo tekrarları Oğuzhan'ın bilgisayarında koşuldu (`turan_day.py`) → Zeynep

- Gönderen: Oğuzhan Elmas (Rover Core; uygulayan Oğuzhan Elmas). Alıcı: Zeynep Çakır. Durum: OPEN (Zeynep'in okuması).
- Ortam: `develop` `87729778`, yerli Humble, varsayılan düz test dünyası (zararsız sanal hedefler), `rover_gateway` + Mosquitto 127.0.0.1, `ROVER_ID=ika-dev-oguzhan` (`scripts/native_env.sh oguzhan`), `ground_station/gateways/gazebo.env` = `MQTT_HOST=127.0.0.1` (git dışı). Kendi 8000 backend'i kapalıydı. Simülasyon kanıtıdır, güvenlik iddiası değildir.
- Sonuç (`workspaces/ground_station/experiments/raw/turan_day_gazebo_20261228_0956/ozet.md`):
  - EXP_GCS_007 bağlantı 5/5; ayrı backend (8010) GEÇTİ.
  - EXP_GCS_009 (H2): en yavaş yanıt 0,156 sn → önerilen `GS_NO_ANSWER_S=10` (varsayılan zaten 10).
  - EXP_GCS_005 (H11): komutlar 10/10 yanıtlandı, komut → yanıt p50 98,3 ms, p95 101,2 ms; durdur → iptal p95 98,0 ms.
  - EXP_GCS_006 hatalar 12/12. Demo 10/13: **D5** (şüpheli nokta 300. sn'de 0), **D11** (`hazard_new` yok; D5'e bağlı), **D7** (`perception_detections` yok).
- Yorum (araç ayarı, ekran hatası değil):
  - D5/D11: Gazebo rover'ı 24 m² kutuyu Fake Rover'dan yavaş tarıyor; tarama sonunda olay kaydına "şüpheli bölge sayısı 1 (aday)" düştü (09:59:18 UTC), ama `SURVEY_TIMEOUT_S = 300` dolduktan sonra. Gazebo için ya süre uzatılmalı (öneri: tarama son aşamaya kadar, en çok 900 sn) ya da kutu küçültülmeli (`inert_01` (3,0; 1,5)'te). Araç senin kodun; ben değiştirmedim.
  - D7: algılama düğümü (`detections:=true`) bu makinede yok; ONNX modeli `~/ika_data` altında indirilmemiş (`ai/tools/fetch_models.sh`, İlker). Model gelince aynı komutla tekrarlanır.
- İlk deneme (09:55 UTC) `ROVER_ID` kabukta olmadığı için 1. adımda durdu; klasörü silindi. Not: `turan_day.py` kökte `.env` arıyor; Gazebo makinesinde `scripts/native_env.sh <kişi>` kaynaklandıktan sonra çalıştırın.

## 2026-12-22 — RTK kalitesi ve harita bağı için MQTT 1.3.0 önerisi (W12, TESLIM H5) → Oğuzhan

- Gönderen: Zeynep Çakır (Ground Station; uygulayan Zeynep Çakır). Alıcı: Oğuzhan Elmas (Rover Core).
- **Öneri** (PR `feature/gs-rtk-prep`, `GS-RTK-PREP-001`; belge (çevrim içi belge)): `telemetry_pose` WGS84 dalına isteğe bağlı `gnss` (`fix_type` none/single/dgps/rtk_float/rtk_fixed + doğruluk, uydu, düzeltme yaşı); yeni retained `rover/{rover_id}/navigation/georeference` (`valid`, `method`, `origin`, `map_x_heading_deg`, `rms_m`, `pair_count`). Kayıt 1.2.0 -> 1.3.0, payload şemaları 1.0.0 kalır, hiçbir alan silinmez. WGS84 komutları kapalı kalır.
- **Hazır olan:** GS okuyor (RTK durumu, haritada RTK halkası ve fark, rapor); Fake Rover `--rtk` ile yayınlıyor; validatorlar geçiyor. Sırayla: önce GS (okuyan), sonra rover_gateway (yazan).
- **Sorular:** 1) Alan adları ve UM982 GGA eşlemesi (0 none, 1 single, 2 dgps, 5 rtk_float, 4 rtk_fixed) uygun mu? 2) `GnssAnchor` hizalaması rover_gateway'den bu konuya çıkarılabilir mi (Gazebo'da `sim_world_origin` + `sensor_models.yaml` `world_origin`)? 3) Dondurmadan önce mi, Ocak'ta mı? 4) Uydu altlığı için çevrimdışı harita kaynağı?
- **Kabul ölçütü:** Oğuzhan onayı (gerekirse ADR) -> PR merge. Onaysız merge edilmez.
- Status: OPEN

## 2026-12-15 — PR #63 (host ağı) yerli makinede denendi ve `develop`'a birleştirildi → İlker

- Gönderen: Oğuzhan Elmas (Rover Core; uygulayan Oğuzhan Elmas). Alıcı: Mustafa İlker Çınar.
- **Sonuç:** PR #63 `f488d83` ile `develop`'ta. İlker'in kendi günlüğündeki çakışmada iki yeni kayıt da korundu (en yenisi üstte).
- **Deneme** (2026-12-15, yerli Ubuntu 22.04 + Humble, CycloneDDS 0.10.5 hem host'ta hem `ika-dev-ai` imajında):
  - Ortam: `ROS_DOMAIN_ID=77` (çalışan simlerden ayrı), `std_msgs/String` konusu, `ai` servisi PR'ın compose dosyasıyla `docker compose --profile ai run`. Kabuktaki `ROS_DOMAIN_ID` `env -u` ile kaldırıldı; kaldırılmazsa compose'daki değeri eziyor.
  - PR #63, varsayılan ayar: konteyner → host **geçti**, host → konteyner **geçti**.
  - `develop`, PR'sız (bridge): host → konteyner **alınmadı**. Değişiklik gerçekten gerekli.
  - İki tarafta `ROS_LOCALHOST_ONLY=1`: iki yön de **geçti** (06:48'te düzeltildi; ilk "alınmadı" sonucu deneme betiğinin hatasıydı: CycloneDDS'in ilk satırdaki uyarısı veri satırını gizlemişti).
- **Bulunan tuzak ve düzeltmesi (Rover Core, `c289485`):** `scripts/native_env.sh` kabukta host yolunu (`file:///home/...`) `CYCLONEDDS_URI` olarak dışa aktarıyor. Compose `${CYCLONEDDS_URI:-...}` yazımıyla bunu konteynere taşıyordu; dosya konteynerde olmadığı için keşif kopuyordu (aynı kabuktan deneme: alınmadı). Compose artık konteyner yolunu sabit kullanıyor; bilerek değiştirmek için `IKA_CONTAINER_CYCLONEDDS_URI`. Düzeltmeyle aynı kabuktan deneme: geçti. Doğrulayıcılar 6/6.
- **Kapanış çöküşü teslimi:** İlker'in 5/5 temiz sonucu alındı; kapalı.
- **Zemin türü (AI-TERRAIN-001, GOOSE):** not alındı. Aralık'ta çevrimdışı deneme, Ocak'ta ADR planı kayıtta. Haritaya ya da güvenlik zincirine bağlantı yalnız ADR ile.
- **Açık soru (ai_perception HANDOFF, madde 3):** TBD kapısı / salt-okunur `profile_status` önerisi P1 profil işiyle birlikte cevaplanacak.

## 2026-12-04 — Algı yönü: ot/zemin türü görüntü işlemeyle -> İlker, Baran; RTK baz istasyonu -> Nisa (bilgi), herkes

- Durum: OPEN (okuma ve görüş)
- Koordinatör: Oğuzhan Elmas. Kayıtları ekip yazdı.
- Neden: simde yalnız LiDAR + SLAM + Nav2 ile ot taştan ayrılamıyor (~11 cm çim engel sayılıyor). Ayrıntı ve problem listesi: `docs/13_roadmap/PERCEPTION_DIRECTION_2026-12.md`, ADR "2026-12-04 — Algı Yönü, RTK Baz İstasyonu ve Renklendirme Arayüzü".
- İlker, Baran (öneri, kesin seçim değil):
  - hedef: kameradan "ot / toprak / taş / su-çamur" gibi zemin sınıfı ve güveni. Motor komutu yok, "güvenli" beyanı yok; haritaya bağlamayı Rover Core yapar;
  - konuşulan seçenekler: SAM ailesi (özellikle etiketlemeyi hızlandırmak için; canlıda MobileSAM gibi hafif sürümler), açık arazi veri setleri (ör. RELLIS-3D, RUGD, GOOSE), Emir Bey'in notu: CPU'da çalışabilen hafif YOLO modelleri ve sınıflandırıcılar;
  - Oğuzhan LiDAR renklendirmesini bitirince bu işe, özellikle SAM tarafına yardıma gelecek;
  - istenen: bu yön hakkında görüşünüzü ve hangi seçenekle başlamak istediğinizi buraya yazın. Yeni ROS konusu gerekirse ADR ile birlikte konuşulur.
  - **İlker yanıtı (2026-12-14, AI-TERRAIN-001; ekip ile).** Yön kabul. Plan: `docs/06_ai_perception/TERRAIN_CLASS_RESEARCH.md`.
    - **Başlangıç:** hafif anlamsal bölütleme (torchvision LR-ASPP / DeepLabV3-MobileNetV3, BSD-3). CPU'da çalışır, dedektör gibi ONNX'e çevrilir.
    - **SAM / MobileSAM:** canlı sınıflandırıcı olarak değil, gerçek kamera gelince kendi verimizi etiketlemeyi hızlandırmak için.
    - **Ultralytics YOLO:** AGPL olduğu için kullanılmıyor (EXP_AI_002 kararı).
    - **Veri, lisanslar kontrol edildi (sponsor nedeniyle):**
      - **GOOSE CC BY-SA 4.0**, ilk seçim;
      - RELLIS-3D CC BY-NC-SA 3.0 (ticari değil), kullanılmıyor;
      - RUGD'nin lisansı doğrulanamadı, kullanılmıyor.
    - **Zamanlama:** Aralık'ta yalnız offline Faz 0 (veri seti kartı, sınıf eşlemesi, ön kayıtlı `EXP_AI_011` temel ölçümü). W10 dondurmasına girmez.
    - **Ocak'ta:** ROS çıktısı için ADR (renkli noktalara sınıf etiketi ya da sınıf görüntüsü topic'i; ad uydurulmadı), `colorize.py` ile LiDAR'a yansıtma, Gazebo segmentasyon kamerasıyla yalnız boru hattı testi.
    - **Çıktı:** olasılık/kanıt; "güvenli" yok. Haritaya bağlama Rover Core'da.
    - **Baran:** zemin dedektörü hattıyla çakışma yok; isterse sınıf eşlemesine katılabilir.
- Nisa (bilgi): RTK düzeltmesi kendi UM982 baz istasyonumuzdan gelecek; baz–araç düzeltme bağlantısı (telsiz/ağ) TBD.
- Mekanik (bilgi): kamera sayısı ve yerleşimi Oğuzhan'la konuşuluyor; LiDAR–kamera direği buna göre çizilecek.

## 2026-12-04 — Kapanış çökmesi düzeltmesi (EXP_SHUTDOWN_001) -> İlker; gece sonuçları -> herkes (bilgi)

- Durum: OPEN (İlker'in denemesi)
- Koordinatör: Oğuzhan Elmas. Gece çalışmasını ekip yaptı.
- İlker:
  - `test_sim_colorized_points` kapanışındaki `component_container` −11 çökmesinin sebebi çözüldü. Hazır kap, bileşen kütüphanelerini yürütücüden önce boşaltıyordu; süreç içi iletim nesnelerinin son bırakılışı boşaltılmış kodda çöküyordu.
  - Düzeltme `develop`'ta: `rover_navigation/scan_container`, yürütücüyü önce yıkar. `lidar_scan_container` artık bununla açılıyor.
  - Yerli kurulumda 78/78 koşuda kapanış temiz, −11 sıfır.
  - İstenen: kendi konteynerinde `test_sim_colorized_points` ×5. Kapanış temiz mi? Sonucu buraya yaz.
  - **İlker yanıtı (2026-12-14, AI-SHUTDOWN-CHECK-001; ekip ile): kapanış temiz, 5/5.**
    - Ortam: `ika-dev-sim` konteyneri (Compose bridge ağı, `develop` olduğu gibi), `origin/develop` `8b6ed48`, `--symlink-install` tam derleme.
    - Sonuç: `rover_bringup/test/test_sim_colorized_points.py` ×5, beşi de `OK OK`; `lidar_scan_container` `scan_container` ile açıldı, −11 yok.
    - Karşılaştırma: düzeltmeden önce (2026-12-03) aynı makinede 5 koşunun 4'ünde −11 görülmüştü.
- Herkes (bilgi):
  - ~10 cm sık ot artık geçiliyor. Tek ayar: `map_projection.yaml` `obstacle_min_height_m` (0.15 m).
  - Simde eğim sınırı 27°'de kaldı (30° denendi, benimsenmedi).
  - Dar hendek köprüsü kodda ama kapalı.
  - Ayrıntı: `DECISIONS.md` "2026-12-04 — Gece" (Proposed, Oğuzhan'ın kararını bekliyor).
- Mekanik (Ahmet / Sümeyye Sultan Çetinkaya): aşılabilir yükseklik ve yan eğim sınırı için gövde altı açıklığı ve kütle merkezi gerekiyor. Simde gövde altı 0.10 m, aşılabilir yükseklik 0.15 m; ölçüm gelene kadar bu bir risk.

## 2026-12-03 — Navigasyon başarısızlık nedenleri ve canlı 3B harita -> Zeynep (Ground Station), herkes (bilgi)

- Durum: OPEN (Zeynep'in kısmı)
- Koordinatör: Oğuzhan Elmas (ADR 2026-12-03 "Eğim 25°, Hedefe Israr ve Navigasyon Başarısızlık Nedenleri", ADR 2026-12-03 "Canlı 3B Harita Yer İstasyonunda")
- Herkes:
  - Operatör hedefi artık hemen pes etmiyor: ulaşılamazsa en yakın ulaşılabilir noktaya gidip yeniden deniyor, sonra gerekçeyle bitiyor.
  - Geçilmez eğim 27° (25° tırmanma + 2° pay; sahibin tasarım değeri, ölçülmedi). 18–27° yalnız başka yol yoksa kullanılır.
- Zeynep, 1 — `mission/status` yeni `error_code` değerleri. Şema değişmedi; `error_code` zaten serbest metin. `detail` İngilizce açıklama taşır. Arayüzde Türkçe etiket önerisi:
  - `GOAL_NOT_TRAVERSABLE` → "Hedef geçilmez zeminde (engel, dik eğim, basamak veya çukur); araç ulaşabildiği en yakın noktada durdu"
  - `GOAL_OUTSIDE_MAP` → "Hedef haritalanan alanın dışında"
  - `GOAL_NOT_REACHED` → "Hedefe sürülebilir yol bulunamadı (kapalı ya da kesik)"
  - `NAV2_ABORTED` artık yalnız harita yokken gelir.
  - Zeynep, 1 yapıldı (2026-12-03, GS-FAILURE-REASONS-001): üç kod önerilen Türkçe etiketle; "Görev durumu" kartında etiket büyük, "Hedefe X.X m kala durdu" (`detail`'den) ve açılır "Ayrıntı"da kod + İngilizce `detail`; görev geçmişinde ve olay kaydında da Türkçe. Bilinmeyen kod olduğu gibi gösterilir. Diğer bilinen kodlar (Fake, survey, komut) da Türkçe. Sözleşme değişmedi.
- Zeynep, 2 — canlı 3B harita: `rover/{rover_id}/mapping/cloud`, şema `interfaces/schemas/mapping_cloud.schema.json`, örnek `interfaces/examples/mapping_cloud.json`, çözme örneği `rover_gateway/map_cloud.py` `decode_points`. İş:
  - arka uç: konuyu dinle; büyük yükü olay akışına koymadan son haritayı tut, 3B panele ver;
  - "3B Harita" paneli: kayıtlı örnek yerine canlı harita;
  - sahte araç: eşdeğerlik için örnek bir bulut;
  - "12 konu" testleri 13'e çıkar;
  - `compatibility/mqtt_contract.yaml` 1.2.0'a aynı teslimde (topic `mapping_cloud`, qos 0, retain false).
  Araç tarafı hazır: ağ geçidi, sözleşmede konu görünce yayına başlar.
- Kabul: Zeynep okuduğunu ve takvimini bu kayda yazar. Sözleşme 1.2.0 commit'i Zeynep'in tüketicisiyle birlikte.
- 2026-12-04 öğleden sonra, Zeynep'in isteği ("Bende ROS yok, test_gateway_map_cloud.py testini sen çalıştırabilir misin?"): Oğuzhan'ın makinesinde, yerli Humble, `develop` `5a6a8d7` kaynağıyla. `test_gateway_map_cloud.py` + `test_map_cloud.py` **7/7 geçti**; `rover_gateway` testlerinin tamamı **62/62**. Gazebo'da birlikte deneme TURAN uyanınca (Zeynep ile).
- Zeynep için uygulama ayrıntıları (2026-12-03 akşam; Oğuzhan Zeynep'e iletecek):
  - **Sebep kodları nerede gelir:** `rover/{rover_id}/mission/status` (qos 1, retain). Görev biterken `state: "failed"`; kod `error_code`'da, açıklama `detail`'de. `detail` İngilizce ve şu cümleyle biter: "Stopped X.X m from the goal." (araç pozu yoksa bu cümle yok).
  - **Öneri:** kartta Türkçe etiket büyük, `detail` küçük ya da açılır "ayrıntı" olarak; mesafe ayrı gösterilecekse `detail`'deki sayı okunabilir. Bilinmeyen yeni bir kod gelirse kodun kendisini göster (ileride kod eklenebilir).
  - Bu kodlar için sözleşme ya da şema değişmez; bugün yapılabilir.
  - **Canlı harita veri biçimi** (`data` alanları; şema `mapping_cloud.schema.json`):
    - `frame_id` `"map"`, `map_stamp` (haritanın zamanı), `voxel_size_m` (0.2), `point_count`, `source_point_count`, `truncated`;
    - `encoding`: her nokta 3 × uint16 little-endian (6 bayt, x y z sırasıyla), `points_b64` içinde base64;
    - gerçek koordinat = `origin.{x_m,y_m,z_m}` + değer × `scale_m` (0.01 m). Renk yok (ADR 2026-11-28: canlı renkli bulut yok).
    - Python karşılığı `rover_gateway/map_cloud.py` `decode_points`; tarayıcıda `Uint16Array` + `DataView` (little-endian) ile aynı hesap.
  - **Boyut ve sıklık:** 5 s'de bir, en fazla 40 000 nokta: ham ~240 kB, base64 ile ~320 kB/mesaj (~64 kB/s). Mesaj olay akışına/günlüğe yazılmamalı. Arka uç yalnız sonuncuyu tutsun, panele ayrı uç noktadan ya da yalnız değiştiğinde versin.
  - **qos 0, retain false:** yeni bağlanan istemci ilk haritayı en geç 5 s sonra alır. Panelde `map_stamp`'ten "harita yaşı" gösterilmesi önerilir; 15 s'den eski haritayı "bayat" diye işaretle (öneri, eşik sizin).
  - **Nasıl denenir:**
    1. `compatibility/mqtt_contract.yaml`'a `mapping_cloud` konusu eklenir (`path: "rover/{rover_id}/mapping/cloud"`, qos 0, retain false, şema yolu);
    2. `sim.launch.py` ile sim + ağ geçidi açılır; ağ geçidi bu konuyu sözleşmede görünce kendiliğinden yayına başlar (araç tarafında ek ayar yok);
    3. `interfaces/examples/mapping_cloud.json` sahte araç ve birim testleri için hazır örnek.
  - Sözleşme 1.2.0 commit'i panel ve testlerle aynı teslimde olsun ki ağ geçidi yayına başlayıp tüketicisiz kalmasın. 1.2.0'ı da sen yazarsın (sözleşme değişikliği, ADR 2026-12-03 kabul edildi).
  - Sorun olursa Rover Core (Oğuzhan) tarafı: ağ geçidi parametreleri `map_cloud_voxel_m`, `map_cloud_max_points`, `map_cloud_period_s` gerekirse ayarlanır.
- Zeynep yanıtı (2 — canlı 3B harita, 2026-12-04, `GS-LIVE-MAP-001`): Okudum. Sözleşme 1.2.0 (`mapping_cloud`, qos 0, retain false) panel, arka uç ve sahte araçla aynı teslimde yazıldı. Arka uç yalnız son haritayı tutar, `GET /api/map/live` ile verir; olay akışına, WebSocket'e ve anlık duruma koymaz. Panelde harita yaşı (`map_stamp`) ve 15 s'den eskiyse "bayat". Fake Rover 5 s'de bir örnek bulut yayınlar (Gateway ile aynı paketleme ve sınırlar). "12 konu" testleri 13. `test_gateway_map_cloud.py`'de "konu yoksa yayın yok" testi artık 1.1.0 kopyasıyla kuruluyor (depo sözleşmesinde konu var); ROS testlerini Rover Core koşmalı. Takvim: Fake ile bitti (PR); Gazebo denemesi TURAN uyanınca.

## 2026-11-30 — Öncelik değişti: önce sağlamlık ve gerçekçi zemin (R18), renkli LiDAR (R17) sonra -> İlker (AI/Perception), herkes (bilgi)

- Durum: DONE (bilgi)
- Koordinatör: Oğuzhan Elmas (ADR 2026-11-30 "Öncelik")
- Herkes:
  - Rover Core sıradaki iş R18 ([plan](../../docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md)): her parkur ≥10 koşu, çakıl/ot/pürüz/kaygan zemin, GLIM dejenerasyon bekçisi;
  - sözleşmeler değişmedi.
- İlker: R17 yarım küre renkli harita R18'den sonra başlar; renkli harita girdisi gecikir. Ot ve çakıllı zemin parkurlarının kamera ve LiDAR verisi tanıma işinde de kullanılabilir (istersen haber ver).
- Kabul: yok (bilgi).

## 2026-11-30 — `sim-v0.3` çıktı (engebeli arazi + dağ) -> herkes (bilgi)

- Durum: DONE (bilgi)
- Koordinatör: Oğuzhan Elmas (ADR "Simülasyon Sürümleri", "R16 Dağ"; kayıt EXP_RELEASE_004)
- Herkes:
  - `main` = `sim-v0.3` etiketi; kapsam ve açık sınırlar: [SIM_V0_3_RELEASE_CHECKLIST.md](../../docs/11_testing/SIM_V0_3_RELEASE_CHECKLIST.md);
  - sözleşmeler değişmedi (ROS 1.4.0, MQTT 1.1.0, payload 1.0.0).
- Bilinmesi gereken davranış değişikliği: `map` çerçevesi artık aracın başlangıç pozu ve yönünde.
  - Önceden GLIM'in rastgele ilk yönüyle ~1.7° dönüktü.
  - Konu, çerçeve adı ya da şema değişmedi.
  - `map`'te kayıtlı eski haritalar yeni koşularla bu kadar dönük görünebilir.
- İlker: renkli bulut ve haritalar `map`'te. R17 renklendirmesi ve tanıma işi aynı çerçeveyi kullanır.
- Zeynep: Ground Station tarafında değişiklik yok. Zorlu arazi dünyası `sim.launch.py world:=rough_terrain` ile açılır (`rough_terrain_v0.5`).
- Kabul: yok (bilgi).

## 2026-11-28 — Yarım küre RGB renklendirme planı (R17) -> İlker (AI/Perception), Zeynep (Ground Station), Ahmet/Sümeyye (Mekanik), herkes (bilgi)

- Durum: OPEN (planlama; uygulama sırası R17)
- Koordinatör: Oğuzhan Elmas (ADR 2026-11-28 "Yarım Küre RGB Renklendirme")
- Herkes: LiDAR'ın yarım küresini kapsayan çoklu kamerayla **gerçek renkli 3B harita**. Renklendirme kayıt sonrası; kalibrasyon ayrı bir araçtan, platform başına dosya. Tasarım ve kaynaklar: [HEMISPHERE_RGB_COLORIZATION.md](../../docs/15_research/HEMISPHERE_RGB_COLORIZATION.md).
- İlker: renkli 3B harita senin görüntü tanıma işinin girdisi olacak. Biçim R17.5'te netleşir; o zamana kadar R15 tek kamera çıktısı geçerli. Önceki "çoklu RGB/panorama İlker/Baran" sahipliği Rover Core'a geçti.
- Zeynep: canlı renkli bulut gelmeyecek; harita parça parça yüklenir (T5). Panorama/3B görüntüleme UI'ı sende.
- Ahmet/Sümeyye: kameralar LiDAR'a olabildiğince yakın, aynı direkte olmalı (paralaks). Sayı, açı ve lens için girdi gerekecek; şimdilik sim yer tutucusu.
- Kabul: ilgililer okuduğunu bu kayda yazar.
- İlker (AI/Perception) okudu, 2026-12-03:
  - Çoklu RGB/panorama sahipliğinin Rover Core'a geçtiği ve renkli 3B haritanın R17.5'te netleşecek biçimle tanıma işinin girdisi olacağı anlaşıldı.
  - O zamana kadar `/perception/lidar/colorized_points` (R15, tek kamera, `map`) ve `/perception/detections` geçerli.
  - 2026-11-30 öncelik değişikliği (önce R18) ve `map` çerçevesinin başlangıç yönüne hizalanması da okundu. Renklendirici TF ile çalıştığı için etkilenmez.
  - R18 çakıl/ot parkur verisi tanıma işi için ilgi çekici; kullanım zamanı İlker'in planında.

## 2026-11-25 — `sim-v0.2` çıktı (engebeli arazi: çukur/hendek/uçurum + eğimler) -> herkes (bilgi)

- Durum: DONE (bilgi)
- Koordinatör: Oğuzhan Elmas (ADR "Simülasyon Sürümleri"; kayıt EXP_RELEASE_003)
- Herkes: `main` = `sim-v0.2` etiketi. Kapsam ve açık sınırlar: [SIM_V0_2_RELEASE_CHECKLIST.md](../../docs/11_testing/SIM_V0_2_RELEASE_CHECKLIST.md). Sözleşmeler değişmedi (ROS 1.4.0, MQTT 1.1.0, payload 1.0.0).
- İlker: W09 tabanı `sim-v0.1` kaldı. İstersen R11 bağlantısı da içeren `sim-v0.2` kullanılabilir.
- Zeynep: Ground Station tarafında değişiklik yok. Zorlu arazi dünyası `sim.launch.py world:=rough_terrain` ile açılır.
- Kabul: yok (bilgi).

## 2026-11-25 — Sürüm kararı: `sim-v0.1` = `c78ba95`, `sim-v0.2` engebeli arazi -> İlker (AI/Perception), Zeynep (Ground Station), herkes (bilgi)

- Durum: CLOSED (2026-12-28: terfiler yapıldı; `sim-v0.2` … `sim-v0.6` çıktı, güncel `sim-v0.6` `af44364`)
- Koordinatör: Oğuzhan Elmas (ADR 2026-11-25 "Simülasyon Sürümleri")
- İlker — W09 için baz: **`sim-v0.1` = `c78ba95`** (2026-11-24; düz alan; EXP_RELEASE_002 18/18). Senin R11 bağlantın (`c920a0e`) bu commit'ten sonra; W09'da R11 gerekiyorsa güncel `develop` kullan.
- Herkes — `sim-v0.2` = engebeli arazide hareket edebilen sürüm (çukur/hendek/uçurum, eğimler; dağ parkuru hedefte). Aday, R16 eğim teslimi ve tam kabulden sonra seçilecek: [SIM_V0_2_RELEASE_CHECKLIST.md](../../docs/11_testing/SIM_V0_2_RELEASE_CHECKLIST.md).
- Herkes — fiziksel açılış: araç açıldıktan sonra **ilk 3 s hareketsiz** kalır (GLIM `NAIVE`, Oğuzhan onayı 2026-11-25). Harita yönü aracın başlangıç yönüdür, coğrafi kuzey değildir.
- Kabul: Oğuzhan `c78ba95`'i `main`'e alır; ilgili kişiler bu kaydı okuduğunu yazar.

## 2026-11-24 — R11 Gateway bağlantısı hazır: tespitler MQTT'de -> İlker (AI/Perception), Zeynep (bilgi)

- Durum: OPEN (İlker'in gerçek dedektörle ölçümü)
- Koordinatör: Oğuzhan Elmas (`R11-GATEWAY-DETECTIONS-059`; ADR "R11/R15 Algılama"; deney `EXP_GATEWAY_004`)
- İlker — PR #36 incelendi ve `develop`a alındı. Engel yok. Tek küçük not: `detections_data`'nın boyut kontrolü `bool`'u da `int` sayar (pratikte etkisi yok).
- İlker — bağlantı (Rover Core):
  - Gateway `/perception/detections`'ı dinler; görüntü boyutunu `/sensors/camera/front/camera_info`'dan alır; `model_version`/`dataset_version`'ı `/perception_detector`'ın salt-okunur parametrelerinden okur (5 s'de bir yeniden; sabit kodlanmamış).
  - En yeni liste saniyede en çok 5 kez, QoS 0, retained değil. Boş liste "tespit yok" olarak gider. Başka çerçeve ya da eksik bilgi: gönderim yok.
  - **Açma:** Gateway `sim.launch.py` içinden açılmaz, ayrı açılır: `ros2 launch rover_gateway telemetry.launch.py detections:=true` (varsayılan zaten `true`). Gerçek dedektör için sim: `ros2 launch rover_bringup sim.launch.py detections:=true`.
  - **Kanıt:** birim 53 test 3/3 (senin 5 testin dahil). Gazebo + broker EXP_GATEWAY_004 3/3 yedek dedektörle: 300 mesaj, 5.00 Hz, geçersiz 0. Aynı test gerçek dedektörle: `R11_REAL_DETECTOR=1 launch_test src/rover_bringup/test/test_sim_gateway_detections.py` (broker gerekli).
- İlker — `sim-v0.1` aday önerisi `c78ba95` (iki tam kabul koşusu; ikincisi 18/18). **Karar verildi (2026-11-25): `sim-v0.1` = `c78ba95`**, yukarıdaki kayıt.
- İlker — aralıklı test (`test_anomaly_list_is_resent_during_a_survey_for_late_ground_stations`): `d348231`'de düzeltildi (sabit 3.5 s yerine en çok 10 s bekler, sonrasında 3/3 tam koşu). Senin dalın o commit'ten önce; güncel `develop` üzerinde geçer.
- Zeynep (bilgi): `perception/detections` artık Gazebo Gateway'den de gelir (şema 1.0.0, değişiklik yok).
- Kabul: İlker W08 ölçümünü (PR #38) gerçek dedektörle koşar ve sonucu bu kayda yazar.

## 2026-11-24 — R16 zorlu arazi: aracın eğim/basamak/merdiven sınırları gerekiyor -> Ahmet, Sümeyye Sultan (Mekanik), Nisa (bilgi)

- Durum: OPEN
- Koordinatör: Oğuzhan Elmas (`R16-DOCS-058`; ADR "R16 Zorlu Arazi Kapsamı"; [ROUGH_TERRAIN_AUTONOMY.md](../../docs/05_autonomy/ROUGH_TERRAIN_AUTONOMY.md) §5)
- Bağlam: araç dağlık, taşlık, eğimli arazide çalışacak; bazı yarışmalar merdiven istiyor ve tankın merdiven çıkabilmesi tasarım gereksinimi. Otonomi bu sınırlara göre eğimi, basamağı ve merdiveni "geçilebilir" ya da "geçilmez" sayacak, devrilme bekçisi bu açılarda yavaşlatıp durduracak.
- Ahmet / Sümeyye — istenen değerler (CAD ya da hesap; ölçülmediyse "tahmin" diye işaretleyerek):
  1. Tırmanılabilir en büyük yokuş ve inilebilir en büyük iniş (derece).
  2. Devrilmeden dayanılabilir yan eğim (derece); kütle merkezinin yüksekliği ve yeri (`base_link`'e göre).
  3. Aşılabilir en büyük basamak yüksekliği (palet ön yüksekliği, varsa flipper).
  4. Merdiven: en büyük basamak yüksekliği, en küçük basamak derinliği, en büyük merdiven açısı; yarışma kuralında yazan değerler varsa kaynağıyla.
  5. Palet ve zemin: palet genişliği, temas uzunluğu, tırnak/kauçuk tipi (simülasyonda sürtünme için).
- Nisa (bilgi): eğim ve merdivende motor akımı ve batarya tüketimi artar; düşük batarya (R12) eşikleri bu yüzden yeniden değerlendirilebilir.
- Şimdilik: değerler gelene kadar simülasyon etiketli yer tutucularla ilerler. Gerçek değer gibi sunulmaz.
- Simülasyon bulgusu (EXP_TERRAIN_001, 2026-11-24), tasarım girdisi olarak:
  - Şimdiki yer tutucu palet (1.3 m stadyum, uç makara yarıçapı 0.12 m) 30° yokuşa çıkıyor, 35°'ye çıkamıyor. 8 cm'den yüksek basamağa ve hiçbir merdivene çıkamıyor; ön makara ekseninin yüksekliği sınır oluyor.
  - Önü 35° kalkık bir deneme profili 20 cm basamağı ve 17/30 cm merdiveni çıktı. Ama zemin temas boyu kısaldığı için platform kenarından inerken araç 57°–71° öne devrildi.
  - Bu yüzden merdiven için şunlar gerekiyor: önde yaklaşma açısı ya da flipper; en az iki basamak burnunu kapsayan zemin temas boyu (17/30 merdivende ≥ 0.69 m); kenar geçişinde öne devrilmeyi önleyen kütle merkezi konumu. Palet profilinin CAD'i gelince simülasyon onunla güncellenir.
- Kabul: mekanik ekip değerleri (ya da "bilinmiyor" diye) bu kayda yazar; Rover Core yapılandırmayı ve testleri günceller.

## 2026-11-24 — R12 düşük batarya davranışı (Gazebo) -> Zeynep (Ground Station, Fake Rover)

- Durum: CLOSED (2026-12-28, Oğuzhan adına ekip: Fake Rover eşikleri 2026-12-01'den beri yerinde, sonraki GS sürümleri ve EXP_GCS koşuları bu davranışla geçti)
- Koordinatör: Oğuzhan Elmas (`R12-LOW-BATTERY-054`; ADR "R12 Düşük Batarya Politikası: Uyarıda Yeni Tarama Reddi, Kritikte Kendi İzinden Dönüş"; deney `EXP_SURVEY_008`)
- Zeynep — Gazebo'nun yeni davranışı (MQTT 1.1.0 / payload 1.0.0 değişmedi; yeni alan yok):
  - **Batarya ≤ %20 (uyarı):** `telemetry/status` `LOW_BATTERY` + `health: warning` (mevcut). Süren tarama devam eder. Yeni tarama reddedilir: `mission/status` `failed`, `error_code: BATTERY_LOW`; `mission/survey_status` `failed`, `completion_code: BATTERY_LOW`, geçerli alan 0. Git ve eve dön serbest.
  - **Batarya ≤ %10 (kritik):** süren tarama durur. Araç kendi gittiği yoldan taramanın başladığı noktaya döner. Tarama `partial` biter; ayrıntıda "battery critical ... retraced own track towards the survey start (… m, succeeded, … m from the start)". Araç eve kendiliğinden gitmez; operatör `return_home` (`reason: low_battery`) gönderebilir.
  - Ayrıca: tarama düğümünün kendi koduyla biten taramalarda `error_code` artık o kod (ör. `BATTERY_LOW`, `NAV2_UNAVAILABLE`); önceden hep `SURVEY_FAILED` idi.
- Zeynep — Fake Rover eşitliği (senin kararın): Fake Rover bataryayı azaltıyor ve `LOW_BATTERY` bayrağını gönderiyor, ama tarama reddi ve kritik geri dönüş yok. Arayüzün iki sağlayıcıda aynı görünmesi için aynı iki eşik ve tepki önerilir. Eşikler yalnız simülasyon yer tutucusu.
- Kabul: Zeynep davranışı gördüğünü ve Fake Rover kararını bildirir.
- Zeynep yanıtı (2026-12-01, `GS-PARITY-LATENCY-001`): Gördüm; Fake Rover'a aynı iki eşik ve tepki eklendi: ≤ %20 yeni tarama `failed` `BATTERY_LOW` (geçerli alan 0), süren tarama sürer; ≤ %10 süren tarama durur, araç kendi izinden tarama başlangıcına döner, tarama `partial` ("retraced own track ..."), eve kendiliğinden gitmez. Eşikler yalnız simülasyon yer tutucusu.

## 2026-11-24 — R11/R15 algılama kararları verildi -> İlker (AI/Perception)

- Durum: OPEN (İlker'in uygulaması bekleniyor)
- Koordinatör: Oğuzhan Elmas (`R11-PERCEPTION-BRINGUP-053`; ADR "R11/R15 Algılama: Model Dağıtımı, Sim İmajında onnxruntime, `detections` Argümanı, R11 İş Bölümü"; ayrıntılı yanıtlar `workspaces/ai_perception/HANDOFF.md`'deki kayıtlarında "Rover Core yanıtı")
- İlker — dört karar da senin önerine yakın onaylandı:
  - `ai-models-v1` pre-release: yükleyebilirsin. Etiket `develop`'ta, başlık "model dosyaları", pre-release işaretli; kural `GIT_WORKFLOW.md`'de.
  - Algılama sim imajında. `Dockerfile.sim`'e `onnxruntime==1.23.2` (CPU) eklendi; imaj yeniden derlenmeli.
  - `sim.launch.py detections:=true` (ve `detections_model:=finetuned|zeroshot`). Model ya da runtime yoksa sim açılır, günlük nedenini ve `fetch_models.sh`'ı yazar.
  - R11: çeviri fonksiyonu (`Detection2DArray` → `perception/detections` verisi) ve birim testleri senin PR'ın; bağlama ve Gazebo testi Rover Core'da. Sürüm meta verisi senin önerdiğin parametre yolundan.
- Senden beklenen:
  1. `ai-models-v1` yüklemesi;
  2. `ai/models/README.md` / `demo_perception.sh`'ta bringup cümlesinin güncellenmesi;
  3. sim imajını yeniden derleyip (`--profile sim build`) model dosyasıyla `test_sim_detections.py`'yi kendi makinende koşman. Rover Core makinesinde ONNX yok; imaj derlemesi de host saati geride olduğu için doğrulanamadı (apt "Release file ... not valid yet"). Yalnız "onnxruntime yok" yolu doğrulandı. Derleme ya da test sonucunu bildir;
  4. çeviri fonksiyonu PR'ı.
- Kapandı: 2026-11-07 GUI kaydı (çalıştırma izinleri zaten 100755, `xhost` küçük harfe düzeltildi).
- Kabul: İlker uygulamaları kendi kayıtlarında bildirir; R11 Gazebo kabulü Rover Core'da.
## 2026-11-24 — Fake Rover taramayı kanıtsız zemin kalmışken "completed / ALL_REACHABLE_CELLS_VISITED" bitiriyor -> Zeynep (Fake Rover)

- Durum: CLOSED (2026-12-28, Oğuzhan adına ekip: Zeynep'in düzeltmesi EXP_GCS_004'te yeniden koşuldu; Gazebo tarafı TURAN günü 2026-12-28'de EXP_GCS_006 hata 12/12)
- Koordinatör: Oğuzhan Elmas (`R12-GCS-PARITY-052`, deney `EXP_GCS_003`; Fake Rover kodu değiştirilmedi)
- Zeynep yanıtı (2026-12-01): Öneri uygulandı. Tamamlama kuralı Gazebo'nun `coverage.completion`'ı ile aynı (ada ya da ulaşılabilir alanın %2'sinden fazlası bilinmeyen -> `partial` + `PARTIAL_UNSCANNED_OR_UNREACHABLE`, gerekçe `detail`'de). Keep-out içindeki rota noktaları silinmiyor, kenarına taşınıyor; araç keep-out içindeyse önce dışarı çıkıyor. Şeritler poligonun üst kenarına kadar yayılıyor. Aynı poligonda ikinci tarama artık 0.1 s'de değil ~45 s'de bitiyor, tutarlı kodla.
- Bulgu: `repeated_anomaly` senaryosunda keep-out yeniden planlaması rotadaki noktaları siliyor. Rota bitince `SurveyRun.finish_phase()` kapsama bakmadan `completed` + `ALL_REACHABLE_CELLS_VISITED` döndürüyor. Gazebo aynı durumu `partial` ve gerekçeyle bitiriyor. Mayın farkındalıklı anlamda bu, taranmamış ulaşılabilir zemini "hepsi ziyaret edildi" diye raporlamak demek.
- Yeniden üretme (`ros2_ws/src/rover_mock/standalone/src` PYTHONPATH'te; `SurveyRun`'ı Fake Rover'ın `step_survey` döngüsü gibi 0.5 m/s, varış toleransı 0.2 m ile sürmek yeter): poligon `(1,0) (4.5,0) (4.5,2.8) (1,2.8)`, `repeated_anomaly`, seed 42.
  - Tarama 1 (0,0)'dan: `completed` `ALL_REACHABLE_CELLS_VISITED`, ama `areas()` = ulaşılabilir 4.0, geçerli 3.3, bilinmeyen 0.7 m², ilerleme %82.5.
  - Hemen ardından aynı poligon, aracın kaldığı (1.37, 1.13) noktasından: 0.1 s sim'de `completed` `ALL_REACHABLE_CELLS_VISITED`, geçerli 1.2, bilinmeyen 2.8 m², ilerleme %30. Araç anomalinin keep-out'u içinde başladığı için yeniden planlama bütün noktaları siliyor.
  - Backend üzerinden canlı da aynı (EXP_GCS_003 f1–f3, 3/3): ikinci tarama 0.5 s'de `completed`, bu yüzden durdurma komutu hiç çalışamadı.
- Öneri (karar senin): rota bitince ulaşılabilir bilinmeyen alan > 0 ise `partial` + `PARTIAL_UNSCANNED_OR_UNREACHABLE` ve gerekçe; araç keep-out içinde başlarsa önce dışarı çıkma ya da açık `partial`. Gazebo'nun karşılığı madde 7 ("reachable only through a suspected-hazard keep-out zone, not entered") ve "survey stopped where it stood" gerekçeleri.
- Kabul: Fake Rover'da tamamlama kodu ve alanlar tutarlı olur ("ALL_REACHABLE" iken bilinmeyen ulaşılabilir alan 0). EXP_GCS_003'ün Fake tarafı yeniden koşulur (`scripts/gcs_backend_drive.py`).

## 2026-11-24 — Ground Station backend Gazebo Gateway'e karşı uçtan uca sınandı (EXP_GCS_001 3/3) -> Zeynep (Ground Station)

- Durum: OPEN (bilgi; karar gerekmiyor)
- Koordinatör: Oğuzhan Elmas (`R12-GCS-E2E-050`, deney `EXP_GCS_001`, test `rover_bringup/test/test_sim_ground_station_backend.py`)
- Zeynep — senin `ground_station/backend`'in (değiştirilmedi, depo kaynağından) Gazebo + Gateway + broker ile tarayıcısız çalıştırıldı. Test arayüzün yaptığını yaptı: `POST /api/missions/survey`, `/api/rover`, `/api/missions` ve `/api/events` yoklaması, `POST /api/missions/{id}/stop`. 3 koşuda:
  - görev `running` → `completed`, tarama madde 7 `partial`;
  - belirti hedefe 0.12–0.15 m;
  - reddedilen mesaj 0, `rover_silent` 0, en büyük poz yaşı 0.50 s;
  - durdurmada 0.1 s'de `cancelled`, 1.6–1.8 s'de durdu.
  Olay metinlerin olduğu gibi kayıtta.
- Nasıl koşulur: sim konteynerinde broker ile `GS_BACKEND_SITE=<uv ortamının site-packages'ı> bash scripts/run_sim_acceptance.sh test_sim_ground_station_backend`. Sim imajında backend bağımlılıkları olmadığı için `GS_BACKEND_SITE` gerekir.
- Bilgi: madde 7 bitişinde olay kaydı "kısmen bitti, %100" ve "Görev: tamamlandı" gösteriyor (K2 teyidiyle uyumlu). Gateway bazen `created`'ı ayrıca gönderiyor; backend'in olay kaydı bunu "oluşturuldu" diye doğru yazıyor.
- Kabul: Zeynep notu gördüğünü bildirir; backend API'si değişirse testteki yolların güncellenmesi için Oğuzhan'a haber verir.

## 2026-11-23 — R12 tarama hata gerekçeleri: lokalizasyon kaybı, LiDAR kaybı, dedektör sessizliği -> Zeynep (Ground Station, Fake Rover)

- Durum: OPEN (bilgi + Fake Rover eşitlik önerisi)
- Koordinatör: Oğuzhan Elmas (`R12-LOCALIZATION-LOSS-047`, `R12-SENSOR-LOSS-048`; ADR'ler "R12 Lokalizasyon Kaybı", "R12 Sensör Kaybı"; deneyler `EXP_SURVEY_005/006/007`)
- Zeynep — Gazebo taramasının yeni davranışı (MQTT 1.1.0 / payload 1.0.0 değişmedi; yeni alan yok, yalnız `mission/survey_status.detail` metni):
  - GLIM düzeltmeleri kesilirse ya da LiDAR durursa araç yerinde bekler. Geri gelince tarama sürer. 60 s sim içinde gelmezse tarama `partial` biter, ayrıntı "map pose not current (localization lost) for 60 s, survey stopped where it stood".
  - Dedektör hiç okuma göndermezse aynı bekleme uygulanır; ayrıntı "no detector readings (detector silent) ...".
  - Kök neden `telemetry/status` hata bayraklarında da görünür (`LOCALIZATION_STALE`, `LIDAR_STALE`; mevcut davranış).
- Zeynep — Fake Rover eşitliği (senin kararın): Fake Rover bu gerekçeleri üretmiyor. UI'nın `partial` + ayrıntı metnini iki sağlayıcıda aynı göstermesi için Fake Rover'a bir hata senaryosu eklenebilir.
- Kabul: Zeynep davranışı gördüğünü ve Fake Rover eşitliği kararını bildirir.

## 2026-11-23 — R12 Gateway: retained görev durumu taze kalır, broker kesintisinden sonra kendiliğinden geri gelir -> Zeynep (Ground Station, Fake Rover)

- Durum: OPEN (bilgi + Fake Rover eşitlik önerisi)
- Koordinatör: Oğuzhan Elmas (`R12-GATEWAY-RECONNECT-046`, ADR "R12 Gateway: Retained Görev Durumunun Tazeliği ve Broker Yeniden Bağlanması", deney `EXP_GATEWAY_002`)
- Zeynep — Gazebo Gateway'in yeni davranışı (MQTT 1.1.0 / payload 1.0.0 değişmedi):
  - Son görevin `mission/status`, `mission/survey_status` ve `navigation/survey_route` mesajları her 10 s'de bir yeniden gönderilir; görev bitmiş olsa da bu sürer, yeni görev başlayana kadar. Backend'in "30 s'den eski retained mesajı reddet" kuralı artık sonradan bağlanan arayüzde sonucu ya da rotayı atmaz. Aynı `route_revision` tekrar gelebilir (yeni `message_id` ile); UI çizimi yinelemeyi yok saymalı.
  - Tarama sırasında `perception/ground_anomalies` tam listesi değişmese de 10 s'de bir yeniden gelir (saniyede en çok bir, retained değil). Tarama ortasında açılan arayüz belirtileri ≤ 10 s içinde görür.
  - Broker yeniden başlarsa (retained mesajlar kaybolur) Gateway en geç ~5 s içinde yeniden bağlanır ve görev durumunu, tarama durumunu, rotayı ve anomali listesini hemen yeniden gönderir. EXP_GATEWAY_002'de 20 s kesintiden sonra yeni bağlanan istemci hepsini 2.3 s'de aldı; görev operatör müdahalesi olmadan `completed` bitti, komut iki kez çalışmadı.
- Zeynep — Fake Rover eşitliği (senin kararın): Fake Rover rotayı zaten 10 s'de bir yeniliyor. Bitmiş görevin `mission/status` ve `mission/survey_status`'unu yenilemiyor; anomali listesini yalnız değişince gönderiyor. UI'yı iki sağlayıcıda aynı görmek için Fake Rover'a aynı iki kural eklenebilir; yoksa UI, bitmiş görev kartını 30 s sonra "bayat" gösterebilir.
- Kabul: Zeynep davranışı gördüğünü ve Fake Rover eşitliği kararını bildirir.

## 2026-11-23 — R15 renkli bulut kanonik simde; `--symlink-install` ile düğüm modülü bulunamıyor -> İlker (AI/Perception), Zeynep (bilgi)

- Durum: CLOSED (2026-11-24; İlker düzeltti, Rover Core `PYTHONPATH` eklemesini kaldırdı)
- Koordinatör: Oğuzhan Elmas (`R15-COLOR-BRINGUP-045`, ADR "R15 Renkli Bulut Kanonik Simülasyon Açılışında", deney `EXP_COLOR_001`)
- İlker — senin handoff'undaki (b) sorusunun renklendirici kısmı (`workspaces/ai_perception/HANDOFF.md`, "Algılama nodları rover akışında çalışmıyor"): `ros2 launch rover_bringup sim.launch.py colorized_points:=true` artık `colorized_points.launch.py`'ni `use_sim_time:=true` ile başlatır (varsayılan kapalı). EXP_COLOR_001 3/3: damgaların hepsi bir tarama damgasına eşit, noktalar görüş alanında, `obstacle_box_large` noktaları durma ve dönüşte kutunun üstünde ve kahverengi. Tespit düğümü dahil değil: (a) konteyner ve (c) model dağıtımı Oğuzhan'ın kararı, ona iletildi.
- İlker — kusur (deneme 1): belgelenmiş `colcon build --symlink-install` ile `colorizer_node.py` (ve `detection_node.py`; ikisi de konteynerde doğrulandı) açılışta `ModuleNotFoundError: No module named 'rover_perception'` verir. Kurulu betik `src/rover_perception/scripts/…` dosyasına sembolik bağdır; Python `sys.path[0]`'ı bağı çözerek `scripts/` yapar, modül ise kurulumdaki `lib/rover_perception/rover_perception/` altındadır. Birim testlerin modülü kaynak ağacından aldığı için görünmüyor. Öneri (senin kararın): betiklerin başında içe aktarmadan önce `sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))` (`abspath` bağı çözmez, kurulum dizinini verir) ya da setuptools sorunu çözülünce `ament_python_install_package`. Rover Core şimdilik `sim.launch.py`'de yalnız bu dahil etme için `PYTHONPATH` ekliyor; düzeltmen gelince kaldırılacak.
- Zeynep (bilgi): canlı simde renkli bulut `/perception/lidar/colorized_points` (`map`, `x,y,z,rgb`, BEST_EFFORT) RViz/rosbridge tarafında görülebilir; MQTT'ye gitmez (ham bulut MQTT dışı). 3B aktarım sınırı T5'te ayrı karar.
- Kabul: İlker kalıcı içe aktarma düzeltmesini yapar ve `test_sim_colorized_points.py` `PYTHONPATH` satırı olmadan geçer.
- İlker yanıtı (2026-11-26, AI-BRINGUP-001; ekip ile):
  - **Düzeltme:** önerdiğin yol uygulandı. İki betik, içe aktarmadan önce `sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))` yapıyor.
  - **Doğrulama, ikisi de `--symlink-install` ile:**
    - `ika-dev-ai`'da `detections.launch.py` ve `colorized_points.launch.py` `PYTHONPATH`'te `rover_perception` olmadan açıldı.
    - Yeni sim imajında (`3364dccd86d3`), `perception_pythonpath()` devre dışı bırakılmış bir **test kopyasıyla** `test_sim_detections.py` (dedektör durumu) ve `test_sim_colorized_points.py` (168 s) geçti.
  - **Senden:** `sim.launch.py`'deki `perception_pythonpath()` satırlarını kaldırabilirsin. Dosya senin; İlker değiştirmedi.
- Rover Core yanıtı (2026-11-24, Oğuzhan; ekip ile): `perception_pythonpath()` ve iki kullanımı `sim.launch.py`'den kaldırıldı. Bu makinede (`--symlink-install`, eski sim imajı, onnxruntime yok) `test_sim_colorized_points` 3 koşuda da renklendiriciyi açtı, `test_sim_detections` geçti ("onnxruntime yok" yolu). Bir koşuda kutu ölçütü düştü (0.867); içe aktarmayla ilgisi yok: GLIM açılışındaki harita yönü hatası (EXP_SLAM_004, ayrı düzeltildi: `NAIVE` açılış). Test artık duruştaki harita yön hatasını da denetliyor (≤ 0.005 rad).
- Durum: CLOSED (2026-11-24; kabul sağlandı)

## 2026-11-23 — R9 Gateway: tarama sırasında `perception/ground_anomalies` MQTT'de; görev başına harita arşivi -> Zeynep (Ground Station), Baran (bilgi)

- Durum: OPEN (bilgilendirme)
- Koordinatör: Oğuzhan Elmas (`R9-GATEWAY-044`, deney `EXP_GATEWAY_001`; ADR "R13 Görev Başına Harita Arşivi")
- Zeynep — yeni MQTT akışı (MQTT 1.1.0 / payload 1.0.0 değişmedi; konu ve şema sözleşmede zaten vardı): `rover/{rover_id}/perception/ground_anomalies` yalnız **etkin bir tarama sırasında** gelir (`mission_id` zorunlu). Her mesaj o anki **tam liste**dir, liste değiştiğinde gönderilir, **en çok saniyede bir**, **retained değil** (sonradan bağlanan istemci eskisini almaz; görev bitince akış durur). Her kayıt: kararlı `anomaly_id`, `map` frame konumu, `position_uncertainty_m`, güven < 1, `observation_count` ≥ 1, `classification: suspected_hazard`, `evidence_source` (şu an `rover_core_deterministic_baseline_until_ai_b4`). UI bunu "şüpheli belirti" diye göstermeli; "mayın", "güvenli", "temiz" dili yok. Belirti noktası ≠ keep-out sınırı (bölge `mission/survey_status.detail`'de alan olarak yazılır).
- Zeynep — uçtan uca kanıt (Gazebo + Gateway + broker, `rover_bringup/test/test_sim_gateway_survey.py`): istemci `command/survey_area` gönderir; aynı `message_id` ikinci kez gönderilince yeniden çalışmaz; `mission/status` `accepted → running → completed` (madde 7 `partial` tarama da görevi bitirir; `mission/survey_status` fazı ve ayrıntısı nedeni taşır); her mesaj şemaya uydu (geçersiz 0). Sonradan bağlanan istemci `mission/status`, `mission/survey_status`, `navigation/survey_route`'u retained alır, anomalileri almaz.
- Bilgi — harita arşivi: tarama bitince araç haritası (`map`, `traversability`, `survey_state`, `hazard_zones`, `points`) görev başına `~/.ros/ika_mission_maps/<görev>/<UTC>/` altına manifest + SHA-256 ile kaydedilir. İnceleme için yalnız özel `/rover_map_archive/*` ad alanında yeniden yayınlanır; **tüketmeyin**, sözleşme konusu değildir. Ground Station'a arşiv aktarımı R10/T5'te ayrı karar.
- Kabul: Zeynep anomali akışını UI'da gösterdiğini (ya da şimdilik göstermeyeceğini) bildirir.

## 2026-11-22 — R14 keep-out zinciri: geçici anomali üreticisi B4 ile değişecek -> Baran (AI), Zeynep

- Durum: OPEN
- Koordinatör: Oğuzhan Elmas (ADR "R14 Dilim 1", deney `EXP_HAZARD_001`)
- Teslim edilen (simülasyon): `/perception/ground_anomalies` → yeni `rover_hazard` paketi (`hazard_zone_manager`) → `/mapping/hazard_zones` (yalnız `SUSPECTED_HAZARD`, yalnız büyür) + Nav2 KeepoutFilter girdisi (özel `/rover_hazard/*` ad alanı; tüketmeyin) → tarama hedefi iptal, taranmış izde geri çekilme, bölgenin etrafından yeniden planlama, operatör onayı yok. ROS 1.4.0, MQTT 1.1.0, payload 1.0.0 değişmedi.
- Baran: `/perception/ground_anomalies` şu an Rover Core'un **açıkça etiketli geçici üreticisinden** geliyor (`rover_survey.anomaly`, `evidence_source: rover_core_deterministic_baseline_until_ai_b4`, survey parametresi `anomaly_baseline`). Algoritma senin EXP_GROUND_001 / PR #19 çevrimdışı temel çizginin kopyası: ε 0.45 m, N_min 4, sinyal² ağırlıklı merkez, U = max(2σ, 0.2 m). B4 düğümün sözleşme mesajını (`GroundAnomaly`: map frame, `anomaly_id` kararlı, `observation_count` ≥ 1, `position_uncertainty_m`, `confidence` < 1) yayınladığında `sim.launch.py`'de `anomaly_baseline:=false` yapılır; `rover_hazard` üreticiden bağımsızdır. Kabul için `rover_bringup/test/test_sim_hazard.py` (EXP_HAZARD_001) B4 düğümüyle de geçmeli.
- Baran — tutarsızlık: PR #19 dokümanlarında dedektör montajı x = +0.48 m; repo simülasyonu `config/simulation/sandbox_dimensions.yaml` `ground_detector_link` x 0.75 m (ön modül yer tutucusu, fiziksel ölçüm değil). B4 konumlandırması değeri bu dosyadan / TF'ten okumalı, kopyalamamalı; fiziksel değer CAD/tezgâhta kesinleşecek.
- Zeynep (bilgi): `mission/survey_status.detail` artık `hazard keep-out X m2, suspected clusters N` ve `hazard replans: ...` içerir; `completed` iken keep-out alanı `unreachable_area_m2` içindedir. Bölge sırasında faz kısa süre `replanning` olur (Gateway zaten `running` eşler). UI keep-out'u "şüpheli tehlike bölgesi" diye göstermeli; "mayın", "güvenli", "temiz" dili kullanılmaz.
- Baran — belirsizlik bulgusu (EXP_HAZARD_001 deneme 2): dedektör hedefi yalnız bir yandan sıyırdığında sinyal² ağırlıklı merkez aracın geçtiği tarafa kaydı; hata 0.30 m, bildirilen `position_uncertainty_m` 0.20 m (U = max(2σ, 0.2) örnek dağılımını ölçer, hedef konumunu değil). Bölge (U + 0.30 m pay) hedefi yine kapsadı. B4'te belirsizlik, tek taraflı geçişte dedektörün algılama yarıçapını da içermeli; kabul testleri iki taraftan geçişte hata 0.11–0.12 m gösterdi.
- Zeynep ve Baran — gösterim notu: `/mapping/survey_state` şüpheli hücreleri dedektör ayak izi diskiyle (yarıçap = şerit genişliği / 2) işaretler; bu alan keep-out bölgesinden geniştir (bölge dışında 0.16–0.32 m²). UI iki katmanı ayrı göstermeli: şüpheli kanıt hücreleri ≠ keep-out sınırı. Rover Core tarafında bu fark R14 sonraki dilimde ele alınacak.
- Bilgi (ADR "R13/R14 Geçiş Maliyeti"): tarama sırasında global maliyet haritasında ikinci bir özel filtre (`/rover_survey/*`) taranmamış poligon zeminini pahalı yapar; Nav2'yi kullanan başka düğümler bu ad alanını tüketmemeli.
- Zeynep — bilgi (ADR 2026-11-23 "R14 Bölge Tepkisi", kanonik madde 7): `mission/survey_status.detail` yeni bir neden yazar: `only through keep-out X m2` (yalnız şüpheli bölgeden geçerek ulaşılabilecek zemin; araç girmez). X > 0 ise tarama `partial` biter ve ayrıntıda "reachable only through a suspected-hazard keep-out zone, not entered" yazar. UI bunu "bölge yüzünden taranamadı, yetkili karar gerekir" diye göstermeli; "güvenli" dili yok. Alan `unreachable_area_m2` içindedir. Sözleşme değişmedi (detail serbest metin).
- Zeynep — bilgi (2026-11-23, R14 kabul 3, `c42f082`): `mission/survey_status.detail` hedef sayımında yeni bir sonuç görünebilir: `goals: map_replan N` ve `probes: hole_map_replan N`. Anlamı: araç bir dönüş noktasına giderken yeni haritada orada dönecek yer kalmadı, hedef bırakıldı ve şerit yeniden bölündü (hata değil, otomatik yeniden planlama). Faz değişmez; sözleşme değişmedi (detail serbest metin). UI bunu ayrıca göstermek zorunda değil.
- Kabul: Baran B4 düğümünün bu sözleşmeyle yayınlayacağını ve montaj değerini TF/dosyadan okuyacağını onaylar; Zeynep `detail` alanlarını gördüğünü bildirir.

## 2026-11-11 — Gateway komut dilimi + ön engel kapısı -> Zeynep (Ground Station)

- Durum: OPEN
- Koordinatör: Oğuzhan Elmas (`GATEWAY-COMMANDS-035`, ADR "Gateway Komut Dilimi" ve "R8 ek")
- Teslim edilen: Canlı simülasyonda (`sim.launch.py navigation:=true`, Gateway `home_xy:=0,0`) UI'nın "Hedefe git / Durdur / Eve dön" komutları Nav2'yi sürer; `mission/status` döner: `accepted → running` (ilerleme %) `→ completed | cancelled | failed`. MQTT 1.1.0 / payload 1.0.0 değişmedi; UI'da kod değişikliği gerekmedi (Oğuzhan'ın bilgisayarında `gs-backend` API ile denendi, reddedilen 0).
- Zeynep'in bilmesi gereken yeni değerler: görev sırasında `operating_state: autonomous`; `fault_codes`'a `OBSTACLE_AHEAD` (araç önünde engel: ileri kapalı, geri/dönüş serbest), `REVERSE_BLOCKED` (haritada arkada engel ya da gözlenmemiş zemin: geri kapalı), `TURN_BLOCKED` (dönüş süpürmesinde haritalı engel); hepsi `health: warning`. `mission/status.error_code`: `PREEMPTED_BY_NEW_MISSION`, `NAV2_UNAVAILABLE` (bag tekrar oynatmada beklenir), `NAV2_REJECTED`, `NAV2_ABORTED`, `HOME_NOT_CONFIGURED`, `WGS84_NOT_SUPPORTED`, `SURVEY_NOT_AVAILABLE` (tarama sunucusu yok, ör. bag oynatma), `SURVEY_REJECTED` (poligon reddi), `SURVEY_POLICY_MISMATCH`, `SURVEY_FAILED`, `INVALID_COMMAND`, `ROVER_ID_MISMATCH`. 2026-11-11 R13 dilim 1: canlı simde "Alan tarama" çalışır; `mission/survey_status` faz `surveying` → `completed`/`partial` ve alanlar, `navigation/survey_route` aday rota (Gateway gönderiyor, Oğuzhan'ın bilgisayarında `gs-backend` ile denendi, reddedilen 0). UI bu kodları gösterirken "güvenli/temiz" dili kullanmaz. 2026-11-21 R13 dilim 2a: engelli alanda tarama artık kilitlenmeden `partial` biter; şerit bölme haritaya göre değişince `navigation/survey_route` aynı görevde yeni `route_revision` ile tekrar gelir (UI en yeni revizyonu çizmeli); engel çevresi bilinmeyen kalabilir. Sözleşme değişmedi. 2026-11-22 R13 dilim 2b: engelli alan artık `completed` bitebilir; `completed` iken de `unreachable_area_m2` > 0 olabilir (engelin kapladığı zemin + dedektörün güvenli payla eremediği bant); `mission/survey_status.detail` nedenleri yazar: `obstacle X m2, beyond detector reach Y m2, route-unreachable Z m2, unknown W m2`. Yalnız route-unreachable > 0 ya da bilinmeyen > %2 `partial` yapar. Tarama sırasında boşluk kapatma turunun rotası yeni `route_revision` olarak gelir. UI `completed`'ı "ulaşılabilir alan politika altında tarandı" diye göstermeli, "güvenli" değil. Sözleşme değişmedi.
- İstenen: hata kodlarını görev kartında okunur göstermek (isteğe bağlı Türkçe etiket); bag oynatırken "Hedefe git"in `NAV2_UNAVAILABLE` alacağını sunumda bilmek.
- Kabul: Zeynep UI'da `autonomous`, `OBSTACLE_AHEAD` ve görev hata kodlarını gördüğünü/eşlediğini bildirir.

## 2026-11-07 — R6 harita denetimi -> İlker (bilgi) ve ekip

- Durum: OPEN (bilgilendirme)
- Koordinatör: Oğuzhan Elmas (`R6-MAP-AUDIT-031`)
- `/mapping/points` artık `map_projection`'ın canlı voksel haritası (~1 Hz, `map`, zemin dahil); ROS 1.4.0 içinde, topic/tip/frame/QoS aynı. GLIM'in düzeltilmiş global haritası özel `/glim_ros/map`.
- İnert hedef işaretleri artık gerçekten (3, 1.5), (-4, -3), (9, 6), (2, -9)'da; önceden hepsi orijindeydi (yalnız görsel; dedektör doğru konumları kullanıyordu).
- İlker: `rover_perception/scripts/detection_node.py` aynı Humble `rclpy` kapanış yarışına açık (`except KeyboardInterrupt` var, SIGINT sonrası `take_message` `RuntimeError`'ı yakalanmıyor). Rover Core düğümlerindeki çözüm: `except RuntimeError: if rclpy.ok(): raise` (ADR "R6 Harita Denetimi"). Uygulama senin kararın.


## 2026-11-07 — R6 tamamlandı; sim LiDAR/kamera montajı değişti -> İlker, Ahmet/Sümeyye

- Durum: OPEN (bilgilendirme)
- Koordinatör: Oğuzhan Elmas (`R6-MAP-PROJECTION-030`)
- `/mapping/map` ve `/mapping/traversability` artık `map_projection` tarafından yayınlanıyor (ROS 1.4.0 içinde; topic/tip/frame/QoS değişmedi).
- Sim montaj varsayımı (`config/simulation/sandbox_dimensions.yaml` `sandbox_v0.5`): `lidar_link` x 0.68 (gövde ön kenarının önü; LiDAR kendi gövdesini görüyordu), `camera_front_link` (0.64, 0, 0.54) aynı mastın üstü. İlker: R15 renklendirme fixture'ı değerleri buradan okumalı, kopyalamamalı. Ahmet/Sümeyye: öne yatık Airy'de sensör düzleminin önünde gövde/kamera kalmamalı; kesin konum CAD ile belirlenecek.


## 2026-11-04 — ROS contract 1.4.0 (R6 GLIM haritalama) -> ekip

- Durum: OPEN (bilgilendirme)
- Koordinatör: Oğuzhan Elmas
- Değişen: `map -> odom` artık `lio_map_bridge` (GLIM LiDAR-inertial) tarafından; `/localization/pose` ve `/mapping/points` üreticisi `lio_map_bridge`; `/sensors/lidar/scan` `base_link` seviye dilimi; `/glim_ros/*` özel alan (tüketmeyin). Sim dünyası ağaçlık-kayalık açıklık, sim LiDAR Airy 96 aday profili, gövde as-is ölçüleri.
- Değişmeyen: MQTT 1.1.0 / payload 1.0.0; Gateway ve Ground Station sözleşmesi aynı.
- İlker/Baran: `map` frame'i ve `/mapping/points` R15 renkli bulut ve anomali konumlandırması için kullanılabilir; kamera ve detections sözleşmesi değişmedi.
- Zeynep: Görünür değişiklik yok; 3B harita aktarımı T5'te.
- Herkes: sim imajını yeniden derleyin (GLIM eklendi).


## 2026-11-04 — TURAN MVP rotası ve eski kayıtlar -> rol sahipleri (TURAN-MVP-ROUTE-025)

- Durum: OPEN
- Koordinatör: Oğuzhan Elmas
- Oğuzhan'ın planı: R sırası aynı; TURAN dilimleri T1-T5 (Airy aday FoV, modül durumu, görev komutları, GNSS heading/RTK, 3B parça aktarımı) R12 sonrası, ADR-gated. Ayrıntı `people/oguzhan_elmas/MVP_PLAN.md`.
- İlker: `workspaces/ai_perception/{ACTIVE_TASK,STATUS}.md` eski (I2 PR #7 `d0a6ca0` 2026-10-26'da merge oldu; Jetson 2026-10-25'ten beri `reported_present_unverified`). Kendi kaydında kapatması istenir.
- Zeynep: `GS-FAKE-002` ACTIVE_TASK/STATUS/HANDOFF hâlâ `IN_REVIEW` (PR #10 `c998a41` merge oldu); `docs/07_ground_station/FAKE_ROVER_ARCHITECTURE.md` checkpoint'i v0.1'de kaldı. `repeated_anomaly` keep-out alanının `unreachable` sayılması survey-state semantiği olarak Oğuzhan ile netleştirilecek; kısmi bitiş (`completed` + `phase: partial`) teyidi Oğuzhan'da bekliyor.
- Baran: AI iş bölümü onayı (2026-10-21) R14 kritik yolu üzerinde.
- Nisa / Ahmet+Sümeyye: aktif görev yok; TURAN modül gücü/CAN ve Airy mast/ön modül/GNSS baseline girdileri T1/T2/T4 ve H1 için gerekli (K2).
- Interface: ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 değişmedi.


## 2026-11-04 — TURAN modüler ürün dokümantasyonu -> rol sahipleri

- Durum: `4c67692` ile `origin/develop` üzerinde paylaşıldı; diğer bilgisayarlar güncel branch'i fetch/pull etmelidir, kendiliğinden dosya güncellenmez.
- Koordinatör: Oğuzhan Elmas. Oğuzhan: R6 sim harita ve modül-aware güvenlik/ADR sırası. İlker+Baran: kamera FoV/kalibrasyon/Jetson yükü ve zemin anomaly. Zeynep: mevcut MQTT ile Fake survey UI ve ayrı 3B/video hedefi. Nisa: modül güç/CAN/interlock ve RF/EMI. Ahmet+Sümeyye: revisioned ön bağlantı ve Airy/UM982 mast/örtme CAD'i. Tuna: SDP kapsam/iddia gözden geçirmesi.
- Kaynaklar: `docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md`, `docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md`, `docs/09_modules/module_standard.md`, `docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md`, `docs/11_testing/TURAN_PRODUCT_VALIDATION.md` ve 2026-11-04 ADR.
- Interface: ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 mevcut; ek kamera, heading, modül ve görev komutları için ayrı accepted ADR + schema/example/parity.
- Kanıt: Bu görev yalnız dokümantasyon ve statik validator; gerçek donanım veya yeni ürün özelliği kabul edilmedi. Her rol ayrı insan sahibi ve kendi AI_WORKLOG'u ile uygulama görevini açar.


## Açık Entegrasyon Teslimleri

### 2026-10-26 - Fake Rover v0.1 ve Ground ürün yerleşimi -> Zeynep

- Status: OPEN
- Kaynak alan: Shared PR review / `GS-PR2-INTEGRATION-017`; kaynak implementasyon Zeynep/the team `GS-FAKE-001` PR #2
- Hedef alan: Ground Station/Zeynep; sonraki Gazebo Gateway entegrasyonu için Oğuzhan
- Koordinatör: Oğuzhan Elmas
- Interface/sürüm: ROS `1.3.0`; MQTT registry `1.1.0`; payload `1.0.0` (değişmedi)
- Teslim edilen çıktı: `ground_station/backend/` FastAPI + tek RoverTransport, `ground_station/frontend/` UI; Fake Rover ayrı `ros2_ws/src/rover_mock/standalone/`. Python uygulaması başına `pyproject.toml` + committed `uv.lock`. V0.1 navigate/stop/return-home dilimi ve sınırları kaydedildi.
- Doğrulama: Kilitli Python 3.10'da 9/9 unit/contract test; gerçek broker/Backend/Gazebo/survey testleri açık.
- Kabul ölçütü: Zeynep'in yeni backend ve survey görevleri exact MQTT/schema ile Fake/Gazebo provider-independent kalır; `scanned_no_indication` safe/cleared olarak sunulmaz.
- Sonraki adım: Zeynep kendi task branch'iyle backend; ardından broker-backed Fake survey senaryoları. Oğuzhan Gateway tarafı ile ayrı entegrasyon kapısı açar.

### 2026-10-26 - Paylaşılabilir proje teknik dosyası -> ekip ve dış okuyucu

- Status: OPEN
- Kaynak alan: Shared coordination / `PROJECT-MASTER-PDF-016`
- Hedef alan: Oğuzhan (Rover Core), Ahmet + Sümeyye Sultan Çetinkaya (Mekanik), Nisa (Elektrik), İlker + Baran (AI), Zeynep (Ground), danışman ve dış okuyucu
- Koordinatör: Oğuzhan Elmas
- Interface/sürüm: Architecture Freeze v0.1; ROS `1.3.0`; MQTT registry `1.1.0`; payload `1.0.0` (değişmedi)
- Teslim edilen çıktı: Root `IKA_Proje_Teknik_Dosyasi.pdf` v0.2; 25.10.2026 envanteri, öncelikli mekanik/elektrik tasarım-kabul zinciri ve yazılım/iletişim bağlamını tek dosyada açıklar.
- Doğrulama: PDF 23 A4 sayfa; tüm sayfalar render/görsel ve metin/taşma açısından doğrulandı. Fiziksel test veya donanım kabulü değildir.
- Kabul ölçütü: Her rol gerçek-owner görevini canonical kaynak ve revizyonla açar; PDF'deki requirement/TBD satırlarını seçilmiş/teslim edilmiş/kabul edilmiş donanım diye sunmaz. Değişen state/contract sonrası PDF güncellenir.
- Sonraki adım: Oğuzhan R2'yi sürdürür; Ahmet/Nisa as-is/electrical evidence için ayrı çalışma kayıtlarını açar.

### 2026-10-25 - Haftalık deadline kontrol listesi -> alan sahipleri

- Status: OPEN
- Kaynak alan: Shared coordination / `DEADLINES-PDF-015`
- Hedef alan: Otonom (Oğuzhan), AI (İlker + Baran), Ground (Zeynep), Elektrik (Nisa), Mekanik (Ahmet + Sümeyye Sultan Çetinkaya)
- Koordinatör: Oğuzhan Elmas
- Interface/sürüm: Architecture Freeze v0.1; ROS `1.3.0`; MQTT registry `1.1.0`; payload `1.0.0` (değişmedi)
- Teslim edilen çıktı: Root `deadlines.pdf`: 14 hafta, rol bazlı işaretlenebilir görevler ve G01-G12 kesişme kapıları. Yazılım 31 Aralık; fiziksel platform 31 Ocak hedefi.
- Doğrulama: PDF yapı/görsel incelemesi; plan, yapılmış iş veya fiziksel parça kabulü değildir.
- Kabul ölçütü: Her alan kendi gerçek-owner task/kanıt kaydını açar; PDF'de yalnız kanıtlanan işaretler atılır. Aralık donanım gelişi teyitsiz plan varsayımıdır; yoksa Fake/Gazebo ile ilerlenir.
- Sonraki adım: Alan sahipleri haftalık maddeleri görev kayıtlarına ve ortak kapılarına bağlar; sözleşme değişirse ayrı ADR uygulanır.

### 2026-10-25 - Physical Platform Architecture -> Role Implementations

- Status: OPEN
- Kaynak alan: Shared architecture / `PHYSICAL-PLATFORM-ARCH-014`
- Hedef alan: Rover Core (Oğuzhan), Electrical (Nisa), Mechanical (Ahmet + Sümeyye Sultan Çetinkaya), AI (İlker + Baran), Ground (Zeynep)
- Koordinatör: Oğuzhan Elmas
- Interface/sürüm: Architecture Freeze v0.1; ROS `1.3.0`; MQTT registry `1.1.0`; payload schema `1.0.0`
- Teslim edilen çıktı: Partial-platform truth, external keyed-control/contactor/fusing/E-stop/charge-interlock architecture, external service panel, rigid LiDAR-camera mast, two GNSS antenna mounts, separate communications mast and core colorized-point contract.
- Doğrulama: Repository/static validators are required at task closure; no schematic, CAD, bench, calibration, Gazebo or physical test is claimed.
- Kabul ölçütü: Each role opens a real-owner task; exact models/ratings/geometry stay evidence-gated; no extra ROS frame/topic or provider-specific UI contract is invented.
- Sonraki adım: Oğuzhan continues R2 and H1 evidence track; Nisa/Ahmet/AI/Ground start only when assigned with their own acceptance criteria. Calendar remains external.

### 2026-10-16 - Mine-Aware Survey Contracts -> Role Implementations

- Status: OPEN
- Kaynak alan: Shared architecture / `MINE-SURVEY-ARCH-013`
- Hedef alan: Rover Core (Oğuzhan), AI/Perception (İlker + Baran), Ground Station (Zeynep), Electrical (Nisa), Mechanical (Ahmet + Sümeyye Sultan Çetinkaya)
- Koordinatör: Oğuzhan Elmas
- Interface/sürüm: ROS contract `1.2.0`; MQTT registry `1.1.0`; payload schema `1.0.0`; Architecture Freeze v0.1 unchanged
- Teslim edilen çıktı: Core 3B/survey architecture, custom ROS messages/action, Gateway schemas/examples, safety terminology, role plan, simulation-only detector frame/requirements and R6/R13/R14 sequence
- Doğrulama: Static validators green; target Humble interfaces/description build and 15/15 description tests green. No survey runtime or hardware evidence exists.
- Kabul ölçütü: Each named role opens a real-owner feature task using its `CONTRACT_USAGE.md`; Fake -> Gazebo integration passes without wire-contract changes; no role claims safe/cleared land or available hardware.
- Sonraki adım: Oğuzhan executes R2/R3; Zeynep starts schema-valid Fake provider; İlker/Baran start anomaly evidence baseline; Nisa/Ahmet wait for explicit hardware phase for exact physical values/CAD.

### 2026-10-02 - Humble/Fortress Target Container Smoke Test

- Status: CLOSED (2026-11-07, `R6-MAP-PROJECTION-030`): canonical rover spawn, single `/clock`, `map -> odom -> base_link` with one owner per edge, canonical sensor/scan topics, sim time and no aliases are automated in `rover_bringup/test/test_sim_{smoke,sensors,drive,localization,mapping}.py` inside the Humble/Fortress image (`docs/11_testing/SIMULATION_SMOKE_TEST.md`). Command authority stays a separate open handoff below.
- Kaynak alan: Architecture Freeze / development environment
- Hedef alan: Rover Core; Oğuzhan
- Koordinatör: Oğuzhan veya açıkça atanacak entegrasyon koordinatörü
- Interface/sürüm: Architecture Freeze v0.1; current ROS contract 1.3.0; MQTT registry 1.1.0 / payload schema 1.0.0
- Teslim edilen çıktı: Ubuntu 24.04.4 host + Jammy/Humble/Fortress container files, exact registries, package skeletons and target image
- Tamamlanan kısım: Host Jazzy leak fixed by hard-pinning Compose `ROS_DISTRO=humble`; `ika-dev-sim` built; all ten package skeletons built inside Humble; Fortress 6.18.0 headless empty world passed
- İstenen eylem: Implement minimum canonical rover launch/model, then verify spawn + `/clock` + exclusive TF ownership + canonical sensor topics using `SIMULATION_SMOKE_TEST.md`
- Doğrulama: Target image/package/headless server evidence recorded on 2026-10-07; no rover launch exists yet
- Kabul ölçütü: Canonical model spawn/clock/TF/sensor topics pass inside Humble container and result is logged under Rover Core and Shared worklogs; command authority is a separate handoff below
- Sonraki adım: Rover Core opens a feature task for minimum kinematic digital twin; this handoff closes only after launch-level acceptance

### 2026-10-07 - Hardware Requirements/BOM -> Mechanical CAD

- Status: OPEN_PARTIAL_INPUT
- Kaynak alan: Rover Core / hardware selection
- Hedef alan: Mechanical; Ahmet Bağcı and assigned team
- Koordinatör: Oğuzhan Elmas
- Interface/sürüm: Hardware BOM revision TBD; REP-103/frame contract frozen
- Teslim edilen çıktı: Selection/CAD process plus reported-present partial-platform record; exact component evidence remains incomplete.
- İstenen eylem: Existing tank as-is survey may be opened; absent sensors/electrical parts stay parametric until exact handoff. Receive canonical CAD/mesh/production package by revision.
- Doğrulama: Architecture/config only; no current CAD/fabrication/as-built evidence exists.
- Kabul ölçütü: Exact accepted BOM and per-component input package recorded; Ahmet opens mechanical task and acknowledges revision
- Sonraki adım: Continue simulation while opening explicitly owned as-is/electrical/CAD tasks; Nisa reviews power/safety interfaces before freeze or energization.

## Kapanan Teslimler

### 2026-10-07 - Nav2 Command Authority Acceptance

- Status: CLOSED (2026-11-11, simülasyon)
- Kaynak alan: ROS contract 1.1 / command safety chain
- Hedef alan: Rover Core; Oğuzhan
- Koordinatör: Oğuzhan Elmas
- Interface/sürüm: Command chain inherited unchanged by current ROS contract 1.3.0; MQTT registry 1.1.0 / payload schema 1.0.0
- Teslim edilen çıktı: Canonical custom Humble launch, simulation-only control config and runtime publisher checker
- İstenen eylem: Run the canonical navigation stack with valid map/TF/scan prerequisites; exercise normal and recovery behavior plus authorized teleop
- Doğrulama: Package build, required launch-argument resolution and live ROS publisher graph passed in target Humble image; forbidden namespace was rejected and every expected publisher was global. Reproducible diagnostic confirmed stale scan is ignored and nonzero command passes in Humble. Normal navigation/recovery/teleop and downstream fail-safe stopping have not run because canonical rover/map/TF/scan and vehicle gate are not implemented
- Kabul ölçütü: `check_velocity_authority.py --full-chain` passes with every publisher in namespace `/`; `/cmd_vel` has exactly one publisher (`collision_monitor`); spin/backup cannot bypass the chain; downstream vehicle gate stops stale command/LiDAR cases
- Ara durum (2026-11-07, ekip for Oğuzhan, MVP R7): Digital twin + map/TF/scan prerequisites are done (R1-R6). Downstream vehicle gate implemented in simulation (ADR 2026-11-07 R7): `rover_bringup/test/test_freshness_interlock.py` runs the real Humble Collision Monitor with an old-stamped scan; Collision Monitor passed 0.2 m/s while `rover_vehicle` actuator stayed 0; scan loss stopped in 0.19 s (sim timeout 0.3 s), command loss in 0.45 s (0.5 s); live Gazebo scan-projection kill stopped the rover in 0.22 s. CONTROL_CHAIN_ACCEPTANCE item 8 has simulation evidence; items 5-6 (normal navigation, spin/backup, teleop) remain for R8. Also new: `lidar_self_filter` removes the rover's own body + front-module box from the cloud before the scan (the dome-forward LiDAR saw the detector marker as a permanent obstacle ~0.7 m ahead); R8 Collision Monitor footprint must cover that box. Note for Ahmet/Sümeyye (Mechanical): the real front module will be in the LiDAR view too; the filter box comes from `sandbox_dimensions.yaml` and must follow the accepted module CAD/as-built.
- Kapanış (2026-11-11, ekip for Oğuzhan, MVP R8, ADR "R8 Nav2 Proje Parametreleri"): project params `rover_navigation/config/nav2_simulation.yaml`; `sim.launch.py navigation:=true`. `rover_bringup/test/test_sim_navigation.py` (EXP_NAV_001), two runs: exact publishers on every stage, `/cmd_vel` only `collision_monitor`; NavigateToPose around `obstacle_box_large` SUCCEEDED, ≥ 1.18 m from the box; spin 1.57-1.59 rad and backup 0.29-0.30 m through `/cmd_vel_nav`; teleop on `/cmd_vel_teleop` overrides Nav2 at the mux, `/cmd_vel` ≤ 0.80 rad/s (smoother), Nav2 resumes; zero direct `/cmd_vel` publisher samples. Item 8 by `test_freshness_interlock` in the same suite (124 tests, 0 failures). Found and fixed: Collision Monitor zone lay inside the scan self-filter box and could never trigger; now just outside it (`sandbox_v0.6`). Known Humble limit: a point inside the stop zone blocks every motion incl. backup/teleop. Physical acceptance stays open under the physical motion gate.

### 2026-11-08 — Gateway telemetri dilimi -> Zeynep (Ground Station)

- Durum: CLOSED (2026-11-11)
- Koordinatör: Oğuzhan Elmas (`GATEWAY-TELEMETRY-033`, ADR "Gateway Telemetri Dilimi")
- Teslim edilen: `rover_gateway` `telemetry_gateway` simülasyonun (canlı veya `ros2 bag play`) konum/durum/batarya bilgisini aynı MQTT sözleşmesiyle (1.1.0 / 1.0.0) yayınlar. Backend/UI'da kod değişikliği gerekmedi; `gs-backend` v0.1 ve frontend bu bilgisayarda Gateway'den beslenerek denendi (reddedilen mesaj 0).
- Zeynep'ten istenen: 13 Kasım sunumu için Ubuntu bilgisayarında `docs/07_ground_station/SIM_TELEMETRY_DEMO.md` bölüm C ile kayıtlı sürüşü oynatıp UI'da göstermek; backend `ROVER_ID` ile Gateway `ROVER_ID` aynı olmalı. Yeni durum değerleri: `runtime_mode: gazebo`; `operating_state` `idle`/`manual`/`stopped`/`fault`; `fault_codes` `LIDAR_STALE`, `VEHICLE_ERROR`, `VEHICLE_STATUS_STALE`, `LOCALIZATION_STALE`, `LOW_BATTERY`. UI bunları gösterirken "güvenli/temiz" dili kullanmaz; `stopped` bir güvenlik duruşudur.
- Sınır: Gateway komut dinlemez; UI'dan navigate/stop gönderilirse cevap gelmez (R8/R9). Harita MQTT'de yok, RViz'de gösterilir.
- Kabul: Zeynep'in makinesinde bag tekrar oynatmasıyla UI'da iz, durum ve batarya görünür.
- Kapanış kanıtı (2026-11-11): Zeynep kendi Ubuntu makinesinde `ika-dev-ros` imajı + `rover_gateway` ile `demo_drive_20261108` kaydını oynattı; UI'da (`ika-dev-zeynep`, `GAZEBO`, sözleşme 1.1.0) iz, konum (x -3.99, y -2.97), yön, hız, batarya %100, `manual`, `sağlık: ok`, reddedilen 0 görüldü (WhatsApp ekran görüntüleri, Oğuzhan iletti). GS tarafında ek değişiklik gerekmedi. Ayrıca Zeynep'in `feature/gs-bag-csv` (PR #26) bag → CSV/Excel çeviricisi ve Kayıtlar paneli bu handoff'un parçası değildir; ayrı GS işi (`GS-BAG-CSV-001`).

### 2026-10-09 - GitHub Branch Protection

- Status: CLOSED
- Kaynak alan: Shared Git/release workflow (`GIT-RELEASE-WORKFLOW-006`, commit `fed37be`)
- Hedef alan: Oğuzhan Elmas; repository administrator
- Uygulayan: Oğuzhan Elmas, GitHub web arayüzünden. ekibin `gh api` ile ayar değiştirmesi izin sisteminde engellendi; ekip yalnız API'den geri okudu.
- Doğrulanan durum: `main` — required check `validate` (strict), PR required (0 approvals), conversation resolution, force-push/deletion blocked, admin enforcement off. `develop` — required check `validate` (non-strict), PR not required, force-push/deletion blocked. Default branch `develop`.
- Kabul ölçütü notu: Ayarlar API'de doğrulandı. CI kapısı ilk gerçek ekip PR'ında gösterildi: İlker'in PR #1'i (`feature/ai-env-pin`) `validate` yeşil olarak `develop`a merge edildi (`7a9beeb`, 2026-10-09).
- Kayıt: `docs/04_software/GIT_WORKFLOW.md` "Verified GitHub State (2026-10-09)"

### 2026-10-02 - Ubuntu / ROS 2 / Gazebo Version Matrix

- Status: CLOSED
- Karar: Linux host Ubuntu 24.04.4 LTS amd64; runtime Ubuntu 22.04 Jammy container; ROS 2 Humble; Gazebo Fortress; CycloneDDS
- Kayıt: `DECISIONS.md`, `compatibility/versions.yaml`, `compatibility/host_profiles.yaml`
- Not: Version choice is closed; only target runtime smoke test remains open above.

## Kayıt Şablonu

- Status: OPEN / ACCEPTED / CLOSED / BLOCKED
- Kaynak alan:
- Hedef alan:
- Koordinatör:
- Interface/sürüm:
- Teslim edilen çıktı:
- Doğrulama:
- Kabul ölçütü:
- Sonraki adım:
