# Status - Ground Station

## 2026-12-24 - GS-DOG-LABEL-REMOVE-001 "Köpek" etiketi kaldırıldı

- İlker'in isteğiyle (köpek sınıfı plandan çıktı) tespit panelinden `dog` = "Köpek" kaldırıldı; gelirse "dog (tanımsız sınıf)" görünür. Şema değişmedi.

## 2026-12-22 - GS-RTK-PREP-001 RTK ve harita bağı hazırlığı (W12)

- MQTT 1.3.0 önerisi: WGS84 konumuna isteğe bağlı `gnss` kalitesi, yeni kalıcı `navigation_georeference`. Fake Rover `--rtk`, `--rtk-offset`. Ekranda RTK doğruluğu, haritada RTK halkası ve "harita farkı" (0,5 m üstü turuncu), "Uydu" çipi durum gösterir. WGS84 komutları kapalı. Rover Core onayı bekleniyor. Bulut: backend 279, Fake Rover 55, frontend 153 + build. GS-HANDOFF-UPDATE-001 merge edildi (#78).

## 2026-12-22 - GS-ANY-COMPUTER-001 Her bilgisayarda tek komut

- `tools/gs_start.py` (broker, Fake Rover, kamera, backend, ekran; `--sunum`, `--gateway gazebo`) ve `tools/gs_test.py` (doğrulayıcılar, Fake Rover, backend, ekran testleri + build) Mac, Linux ve Windows'ta aynı komutla çalışır; yalnız standart kitaplık. Bulgu ve düzeltme: EXP_GCS_005 canlı 3B haritayı (`mapping_cloud`, tasarım gereği WebSocket'e gitmez) "kayıp" sayıyordu; artık ayrı sayılıyor. `turan_day.py` Fake Rover ile 6/6. Sözleşme değişmedi.

## 2026-12-17 - GS-HANDOFF-UPDATE-001 Teslim paketi güncel

- TESLIM.md (W14 sonrası eklenenler tablosu, EXP_GCS_009, bugünkü test sayıları), DEMO_PAKETI.md (kanıt 18–22), kılavuz; teslim klasörü ve zip yeniden üretildi, EXP_GCS_008 ekran kaydı yeniden yapıldı. GS-DOG-LABEL-001 merge edildi.

## 2026-12-17 - GS-DOG-LABEL-001 "Köpek" etiketi

- Tespit panelinde `dog` "Köpek" (kendi `animal` türü, pembe); model sınıfı eklediğinde GS'de ek iş yok. Şema değişmedi. frontend 149 + build (bulut). GS-TURAN-DAY-001 merge edildi.

## 2026-12-17 - GS-TURAN-DAY-001 Gazebo tekrarları için tek komut

- `tools/answer_time.py` (EXP_GCS_009) komut yanıt süresini ölçüp `GS_NO_ANSWER_S` önerir; `tools/turan_day.py` TURAN uyanınca 007 denetimi, 009, 005, 006 demo + errors'ı tek komutla koşar (TURAN'da hiçbir şey durdurulmaz). Bulutta Fake Rover ile denendi. Bulgu: aynı rover için iki backend birbirini broker'dan düşürür (bilinen davranış). GS-AREA-3D-001 merge edildi.

## 2026-12-17 - GS-AREA-3D-001 3B alan çizme

- 3B görünümde "Alan çiz": tarama alanının köşeleri 3B haritada tıklanarak seçiliyor (2B haritadaki taslakla aynı; çizmek göndermez, görev yine "Görevi Oluştur ve Başlat" ile). Sözleşme değişmedi. frontend 148 + build (bulut). GS-FAKE-SCENARIOS-002 merge edildi.

## 2026-12-17 - GS-FAKE-SCENARIOS-002 Fake Rover senaryoları

- Fake Rover'a `noisy_duplicate`, `degraded_detector`, `localization_loss` eklendi; GROUND_SURVEY_UI.md'deki 8 senaryonun hepsi Fake Rover'da var. Sağlık kodları (`DETECTOR_DEGRADED`, `LOCALIZATION_LOST`, `LOW_BATTERY`) ekranda Türkçe. Sözleşme değişmedi. Fake Rover 50, frontend 146 + build, backend 261 passed (bulut). GS-SURVEY-HISTORY-001 merge edildi.

## 2026-12-17 - GS-SURVEY-HISTORY-001 Tarama geçmişi

- Rota revizyonları ve şüpheli nokta değişiklikleri veritabanında silinmeden saklanıyor (`revisions` tablosu); görev raporunda "Rota revizyonları" ve "Şüpheli nokta geçmişi" bölümleri. Sözleşme ve uçlar değişmedi. backend 260 passed (bulut).

## 2026-12-17 - GS-SMALL-FIXES-001 H2 ve H4

- "Yanıt yok" uyarısının süresi `GS_NO_ANSWER_S` ile ayarlanıyor (3–120 sn, varsayılan 10; TESLIM H2 kapandı). Backend `GS_HTTP_REMOTE=allowed` (yalnız kabukta) olmadan bu bilgisayar dışında dinlemiyor (H4'e koruma; giriş/rol hâlâ TBD). backend 255 passed (bulut).

## 2026-12-17 - GS-MISSION-DB-001 Görevler kalıcı (SQLite)

- Görevler, rapor verisi (komut, tarama sonucu, şüpheli noktalar) ve olaylar `ground_station/backend/logs/missions.sqlite3` dosyasında. Backend yeniden açılınca görev listesi ve eski görevlerin PDF/CSV raporu yerinde (TESLIM H3 kapandı). `GS_DB=off` eski davranış. Uçlar ve MQTT sözleşmesi değişmedi. backend 239 passed; frontend 145 passed + build; EXP_GCS_008 12/12 (bulut).

## 2026-12-04 - GS-REPORT-EXPORT-001 Görev raporu PDF/CSV

- "Veri & Raporlar" -> "Görev raporu": görevi seç, PDF ya da CSV indir. Raporda künye (mod, UTC zaman, harita çerçevesi, coğrafi referans, yazılım ve sözleşme sürümü), görev özeti, tarama sonucu, şüpheli noktalar (aday) ve olaylar; her raporda "Rover kanıtı arazi temizleme sertifikası değildir." MQTT sözleşmesi değişmedi; iki salt-okunur HTTP ucu eklendi. backend 226 passed; frontend 145 passed + build (bulut).

## 2026-12-04 - GS-MEASURE-3D-001 3B haritada ölçme

- 3B haritada (Operasyon ve 3B Harita) "Ölç" ile noktalara tıklayarak mesafe ve alan ölçülüyor: toplam/yatay uzunluk, yükseklik farkı, üstten alan (m²) ve çevre. Yalnız ekranda; sözleşme değişmedi. backend 219 passed (değişmedi); frontend 141 passed + build (Mac).

## 2026-12-03 - GS-FAILURE-REASONS-001 Başarısızlık sebepleri Türkçe, "Sırt çantası"

- Görev başarısız olunca sebebi Türkçe görünüyor (ör. "Hedef haritalanan alanın dışında", "Hedefe 3.4 m kala durdu"); kod ve İngilizce açıklama "Ayrıntı"da. Tespit panelinde `backpack` artık "Sırt çantası" (simülasyonda "(test işaret nesnesi)"). Sözleşme değişmedi. backend 219 passed; frontend 128 passed + build (Mac).

## 2026-12-04 - GS-LIVE-MAP-001 Canlı 3B harita ekranda

- 3B harita paneli artık roverın canlı haritasını gösteriyor (MQTT 1.2.0 `mapping/cloud`, 5 sn'de bir, 0.2 m'de bir nokta, renk yok): başlıkta "canlı · N sn", 15 sn'den eskiyse "bayat". Kayıtlı renkli örnek bulut "örnek" düğmesiyle hâlâ açılıyor. Fake Rover da örnek bir canlı harita yayınlıyor. backend 215 passed; Fake Rover 43 passed; frontend 120 passed + build (Mac). gs_e2e_check demo 13/13 geçti (Mac, Fake Rover; D13 canlı 3B harita panele geliyor, anlık durumda değil).

## 2026-12-03 - GS-OPS-LAYOUT-FIX-001 Operasyon ekranı düzeltildi

- 1440 px laptop ekranında Operasyon sayfası pencereye sığıyor: sekmeler tek satır, 3B bulut ortada ve kesik değil, 2B harita kutuyu dolduruyor, Gateway etiketi anlaşılır. Uçlar değişmedi. frontend 111 passed + build (Mac).

## 2026-12-03 - GS-H1-ORPHANED-001 H1 düzeltildi

- Yeniden başlayan rover görevi unutursa (5 sn `idle` ve görevden söz yok) ekran o görevi artık "sürüyor" göstermiyor: "sonuç gelmedi", olay kaydında uyarı. EXP_GCS_008 yeniden: PASSED, 11/11 kontrol geçti (S0–S8 ve H1 için S3b: rover, broker ve backend kesintisi ve dönüşü ekranda görüldü, unutulan görev aktif kalmadı).

## 2026-12-03 - GS-HANDOFF-001 W14 teslim paketi ve kaynak etiketleri

- Ekranın her panelinde veri kaynağı yazıyor: üst çubukta `KAYNAK: FAKE / GAZEBO / FİZİKSEL`, rover kartı, kamera (`KAMERA`, `TESPİT`), 3B harita (`ÖRNEK`), Ayarlar'da "Veri kaynakları". Olay kaydının her satırında `source` var (CSV'de de).
- Teslim belgeleri: `ground_station/KULLANIM_KILAVUZU.md`, `TESLIM.md` (HTTP şeması `backend/openapi.json`, WebSocket mesajları, EXP_GCS_001–008 metrikleri, H1–H11 açık hatalar), `DEMO_PAKETI.md` (17 kanıt kaynağıyla; fiziksel kanıt henüz yok).
- Bağlantı kopması ekran kaydı (EXP_GCS_008, Fake Rover, tek bilgisayar): PASSED, 10/10 kontrol geçti (S0–S8: rover, broker ve backend kesintisi ve dönüşü ekranda görüldü). Video ve adım resimleri teslim klasöründe (git dışı).
- Bulgu H1: rover yeniden başlayıp görevi unutunca Ground Station görevi "sürüyor" göstermeye devam ediyor (Durdur ile kapanıyor); ayrı düzeltme.

## 2026-12-02 - GS-GATEWAY-ENDPOINT-001 W10 fiziksel Gateway adres ayarı ve UI contract dondurma

- Gateway değiştirmek artık yalnız ayar: `GS_GATEWAY=fake|gazebo|physical` -> `ground_station/gateways/<ad>.env` (broker adresi, şifre, TLS, video adresi). Ekran, HTTP uçları ve WebSocket aynı kalıyor; üst çubukta ve Ayarlar'da hangi Gateway'e bağlı olunduğu görünüyor.
- Fiziksel roverda hareket komutları güvenlik kabulüne kadar kilitli (`409 PHYSICAL_MOTION_BLOCKED`), Dur her zaman gider. Adres boşsa backend açılmaz, tahmin edilmez.
- `gateway_check.py check` fiziksel Gateway'e ilk bağlantıdan önce ağ, giriş, TLS, rover ve video adresini komut göndermeden dener. EXP_GCS_007 provası (TLS + şifreli broker, Fake Rover): PASSED, 24/24 kontrol geçti (fake 5/5, fiziksel prova TLS+şifre 8/8, kilit açık 3/3, yanlış şifre 3/3, yanlış sertifika 3/3, adres boş 1/1, UI contract aynı 1/1).
- UI contract dondu: `ground_station/UI_CONTRACT_FREEZE.md`, `test_ui_contract.py`. Fiziksel değerler (adres, TLS/şifre, ROVER_ID, video) Rover Core'dan bekleniyor.

## 2026-12-02 - GS-E2E-DEMO-001 W09 uçtan uca demo, hata durumları, video

- Tek araç (`gs_e2e_check.py`) operatör gibi tüm akışı dener: bağlantı, noktaya git, tarama + şüpheli nokta, yazılı/sesli taslak onayı, durdur, eve dön; operatör hataları; rover ve broker kesintisi; kamera ve MediaMTX kesintisi. EXP_GCS_006 (Fake, Mac): 46/46 kontrol geçti (uçtan uca demo 12/12, kullanıcı hataları 12/12, rover kesintisi 5/5, broker kesintisi 7/7, video 10/10).
- Kapatılan açıklar: kesişen/küçük alan backend'de de reddediliyor (`POLYGON_INVALID`); kapalı rovera giden komut 10 sn sonra "yanıt yok" uyarısı veriyor; düğmeye çift basış tek görev gönderiyor; "engeli yok say" sesli isteği reddediliyor; sahte kamera durunca ffmpeg de duruyor.
- Video MQTT'ye hiç girmiyor (en büyük MQTT mesajı birkaç KB); WebRTC oynatma ve kesintiden kendiliğinden dönüş ölçüldü. Gazebo kısmı TURAN uyanınca.

## 2026-12-02 - GS-VOICE-DRAFTS-001 W08 sesli/yazılı istekten görev taslağı

- Görev komutlarında "Sesli İstek" sekmesi: operatör konuşur veya yazar, backend bunu tek bir üst düzey taslağa çevirir (git, tara, dur, eve dön); taslak haritada önizlenir, yalnız "Onayla ve gönder" ile bir kez gider.
- Sürüş komutları (ileri git, sola dön, hız, motor) ve güvenlik atlatma reddedilir; eksik koordinat tahmin edilmez. Contract değişmedi.

## 2026-12-01 - GS-TURAN-GROUND-LAYOUT-001 W10 TURAN Ground ekran düzeni

- Ekran TURAN Ground tasarımına taşındı: üstte 6 sekme; Operasyon tek ekranda rover kartı, hızlı komutlar, kamera, harita + görev komutları, 3B harita, görev durumu, katmanlar ve uyarılar.
- Sözleşmede olmayan kutular (RTK kalitesi, sıcaklık, duraklat, manuel kontrol, panorama, modül, şerit aralığı/hız, tahmini süre) "yok/TBD" yazıyor; referans görseldeki sayılar gösterilmiyor. Ekrandaki Durdur fiziksel E-stop değildir notu eklendi.

## 2026-12-01 - GS-PARITY-LATENCY-001 W09 eşitlik ve gecikme

- Fake Rover artık Gazebo ile aynı tamamlama kodunu ve batarya tepkisini veriyor; EXP_GCS_003'ün Fake tarafı yeniden koşuldu (EXP_GCS_004).
- Gecikme ölçüldü (EXP_GCS_005, tek bilgisayar): EXP_GCS_004 3/3; EXP_GCS_005 A PASSED (rover->ekran p95 10.1 ms, durdur p95 10.0 ms), B PASSED (p95 9.6 ms, durdur p95 11.2 ms), 673 mesajda kayıp/değişen 0.
- Gazebo ölçümü TURAN uyanınca.

## 2026-12-01 - GS-LIVE-CAMERA-001 W08 canlı ön kamera

- Ekranda canlı ön kamera var (MediaMTX ile WebRTC); Mac'te sahte kamerayla doğrulandı.
- Gazebo kamerası için rover tarafında RTSP yayıncısı ve VIDEO_TRANSPORT ADR'ı bekleniyor (Oğuzhan).

## 2026-12-01 - GS-HAZARD-OVERLAY-001 W07 dedektör tehlike overlay'i

- W07 tamamlandı: renkli bulut + tespitler (PR #33) ve şimdi tehlike overlay'i.
- Gazebo denemesi TURAN uyanınca yapılacak.

## 2026-11-30 - GS-SURVEY-FIXES-001 G03 takip düzeltmeleri

- Panelde "şüpheli: 0" ile rapordaki 1 küme çelişkisi giderildi (bölge sayısı ve nokta sayısı ayrı).
- Yeniden başlatılan simden kalan eski görev artık aktif görünmüyor.

## 2026-11-30 - GS-G03-GAZEBO-001 G03 Gazebo kısmı tamam

- GS'den çizilen alan Gazebo'da rover_gateway üzerinden tarandı: completed %100, 8/10 m², ulaşılamayan 0, 1 şüpheli küme. G03 (29 Kas) kapısının Gazebo kısmı kapandı.
- TURAN CPU'da tarama + model birlikte kararsız (GPU yok); tarama modelsiz koşuldu.

## 2026-11-30 - GS-LIVE-DETECTIONS-001 Canlı tespitler doğrulandı

- Gerçek model tespitleri (TURAN Gazebo + RF-DETR → Gateway → broker) Ground Station ekranında görüldü: İnsan %94, İşaret nesnesi %92 doğrulandı, reddedilen 0. GS kod değişikliği gerekmedi.
- TURAN tekrar erişilebilir (Tailscale 100.116.115.40). Docker GPU yok, model CPU'da kare başına ~65 ms.

## 2026-11-26 - GS-HARDWARE-GNSS-001 (W06) donanım teslim durumu + düşük GNSS fix koruması

- Sağ sütunda "Donanım teslim durumu" paneli: `config/hardware/bom.yaml` salt okunur; Ölçüldü 0, Geldi (ölçülmedi) 7, Gelecek 0, Gelmedi 16 (2026-10-25 dosyası). Ekrandaki verinin simülasyon olduğu ayrıca yazılır.
- Düşük GNSS fix koruması: mutlak konum yalnız RTK fixed ile; contract'ta fix alanı olmadığı için şu an hep kapalı. WGS84 konum gelirse sayı gösterilmez ("WGS84 gizlendi" + uyarı), WGS84 hedefi `409 GNSS_FIX_LOW`.
- Fake regresyonu geçti (navigate, alan taraması, yeniden bağlanma testi). Gazebo regresyonu TURAN açılınca.

## 2026-11-26 - GS-G03-REHEARSAL-001 G03 provası (Ground tarafı)

- Ground Station tarafı G03 akışı uçtan uca çalıştı (Fake Rover): alan seçimi, tarama, şüpheli nokta, görev durumu, olay kaydı, 3B görünüm, broker kesintisinden kendiliğinden dönüş.
- Gazebo kısmı açık: develop'taki `rover_gateway` ile GS'de kod değişikliği gerekmiyor (yalnız `MQTT_HOST`), ama TURAN 2026-11-26 itibarıyla 10 gündür çevrimdışı.

## 2026-11-26 - GS-FAKE-RECONNECT-001 Fake Rover yeniden bağlanma

- Fake Rover broker geri gelince en geç ~10 sn'de yeniden bağlanır (önce 22 sn ölçülmüştü; paho varsayılanı 120 sn'ye kadar çıkar). Gateway ve backend ile aynı sınır.
- Doğrulama 2026-11-26 macOS: Fake Rover 21 test (gerçek broker kesinti testi dahil).
- G03 hazırlığı: develop'taki `rover_gateway` survey_area dahil uçtan uca çalışıyor (EXP_GATEWAY_001); GS'de kod değişikliği gerekmiyor, yalnız `MQTT_HOST`. TURAN 2026-11-26 itibarıyla 10 gündür çevrimdışı; prova TURAN açılınca ya da Oğuzhan'ın bilgisayarında yapılacak.

## 2026-11-25 - GS-EVENTS-RECONNECT-001 (W05) olay kaydı, yeniden bağlanma, 2B/3B senkron

- Backend: `events.py` (yalnız değişiklikler olay olur: broker bağlandı/koptu/ulaşılamıyor/geri geldi + kesinti süresi; rover ilk veri/10 sn sessiz/geri; komut gönderildi/broker yokken engellendi/şema hatası; görev durumu, tarama fazı, yeni şüpheli nokta; telemetri durum/sağlık değişimi; reddedilen mesaj 30 sn'de bir). `GET /api/events`, /ws snapshot'ında olay listesi + canlı `event` mesajı. Olaylar `ground_station/backend/logs/events.jsonl` dosyasına da yazılır (git dışı), yeniden açılışta geri okunur. Komutlar broker yokken bekletilmez (503).
- Frontend v0.5: haritanın altında "Olay kaydı" paneli (filtre, CSV indir); ekran kendi backend bağlantı olaylarını ekler; backend yokken broker "?" gri; Türkçe komut hata metni; 3B görünüm 2B katmanlarını aynı veriden çizer (alan, çizilen poligon, geçilen yol, plan rota, iz, şüpheli/belirsiz noktalar, hedef), "Rover" düğmesi.
- Yeniden bağlanma testi `tests/test_reconnect.py`: kendi mosquitto'sunu boş bir portta açar, kapatır, aynı portta tekrar açar; backend kendiliğinden bağlanır, abonelikleri yeniler, yeni komut rover'a ulaşır, kesintide reddedilen komut hiç ulaşmaz.
- Doğrulama 2026-11-25 macOS: backend 44 passed, frontend [2m[22m [1m[32m44 passed[39m[22m[90m, build temiz; canlı: mosquitto ve backend kapatılıp açıldı, olay paneli kesinti sürelerini gösterdi.

## 2026-11-25 - GS-PERCEPTION-VIEW-001 (W07) AI tespitleri ve renkli 3B bulut

- Fake Rover tarafı: `rover-mock-detections` AI örneğindeki `detections.jsonl` mesajlarını `rover/{ROVER_ID}/perception/detections` üzerine kayıttaki hızda yeniden yayınlar (rover_id, message_id, timestamp yenilenir; tespitlere dokunulmaz; her mesaj gönderilmeden şemayla doğrulanır).
- Backend: `GET /api/cloud` (manifest özeti, `simulated`), `GET /api/cloud/{name}` (yalnız `colorized_scan.ply` / `colorized_map.ply`; `GS_CLOUD_DIR`, varsayılan AI örnek klasörü). Canlı 3B aktarım TBD.
- Frontend v0.4: "Kamera tespitleri" paneli (16:9 kamera çerçevesinde kutular, liste, model/veri sürümü); `backpack` = "İşaret nesnesi" (mayın/tehlike yazılmaz); boş liste "Şu an tespit yok", 3 s mesaj yoksa "Tespit yayını yok"; son 3 mesajın en az 2'sinde görülmeyen nesne "doğrulanıyor" (tek karelik yanlış alarm, örnekteki kamyon); `runtime_mode` "real" değilse "simulated" etiketi. "3B bulut" sekmesi: Three.js + PLYLoader, `map` çerçevesi, z yukarı (REP-103), rover işareti local_map pozundan.
- Doğrulama 2026-11-25 macOS: Fake Rover 18, backend 30 + 1 skipped, frontend 29 test, build temiz; canlı replay ile panel ve 3B görünüm denendi.

## 2026-11-11 - GS-BAG-CSV-001 Bag kayıtları CSV/Excel + Kayıtlar paneli

- `ground_station/tools/bag_to_csv.py`: rosbag2 (sqlite3/mcap) -> her topic için bir CSV, `summary.json`, isteğe bağlı tek Excel. ROS gerekmez (`uv run --no-project --with rosbags --with openpyxl python ...`). Büyük diziler (harita, nokta bulutu) yalnız eleman sayısı olarak yazılır.
- Backend: `GET /api/bags` (`~/ika_bags` altındaki bag'lerin metadata.yaml özeti + hazır dosyalar), `GET /api/bags/{bag}/files/{dosya}` (yalnız .csv/.xlsx, klasör dışına çıkış engelli). Bag içi backend'de açılmaz.
- Frontend: sağ sütunda "Kayıtlar" paneli (tarih, süre, boyut, topic ve mesaj sayıları, "CSV hazır"/"çevrilmedi", indirme bağlantıları).
- Doğrulama 2026-11-11 macOS: `demo_drive_20261108` (101 s, 14 topic, 33050 mesaj) çevrildi; backend 32 passed; frontend testleri ve build temiz; panel ve Excel indirme tarayıcıda denendi.

## 2026-11-07 — süreç düzeltmesi

`GS-SURVEY-UI-001` PR #23 `4721810` ile `origin/develop` üzerindedir; eski `PR'a hazır/IN_REVIEW` ve “Oğuzhan teyidi bekleniyor” satırları tarihsel kesittir. Fake Rover'ın `completed + partial` semantiği geçerlidir; RTK kalite alanı yokken `bilinmiyor` gösterimi doğrudur. `GS-SIM-BRIDGE-001` ayrı feature dalında Zeynep'in geliştirme işi olarak kalır; bu kayıt onun doğrulama veya merge kanıtı değildir. [Yetki kararı](../../docs/01_team/DECISION_AUTHORITY.md) uyarınca Ground iç işler ve CI-yeşil `develop` teslimi kaptan onayı beklemez.

## 2026-11-07 - GS-SURVEY-UI-001 (W03) PR'a hazır

- Backend `POST /api/missions/survey` (202): poligonu `command/survey_area` olarak (local_map/map, `survey-policy-v0.1`) şemayla doğrulayıp gönderir; 3 köşeden az poligon 422.
- Frontend v0.3: "Hedef" / "Alan tarama" sekmeleri; haritada poligon çizme, geri al, temizle; kendini kesen, 3 köşeden az ya da 1 m²'den küçük poligon gönderilmez. Ayrı katmanlar: tarama alanı, geçilen şerit, plan rota (kesik), şüpheli (kırmızı elmas + belirsizlik çemberi) ve belirsiz ("?") noktalar; tarama paneli (faz, alan çubuğu, sayılar, route revizyonu, bitiş kodu, eski veri etiketi). Durum panelinde konum kaynağı: local_map, "RTK: bilinmiyor", WGS84 doğrulanmadı.
- Terimler: "suspected_hazard" ve "scanned_no_indication"; ekran hiçbir yere "güvenli" demez.
- Doğrulama 2026-11-04 macOS: backend 25 (broker ile), frontend 20 test, build temiz; canlı Fake Rover taraması completed (24 m² istenen, 14 m² tarandı, 6 m² ulaşılamaz, 1 şüpheli nokta, route rev 2).
- Ayrıca 2026-11-07: Oğuzhan'ın Gazebo simülasyonu TURAN'da salt okunur köprüyle (`GS-SIM-BRIDGE-001`, ayrı dal `feature/gs-sim-bridge`) bu ekrana bağlandı; ekran koduna dokunmadan yalnız `MQTT_HOST` değişti (W04 ilk madde için ön kanıt).

## 2026-11-04 Git durum düzeltmesi (Oğuzhan/Zeynep Çakır doküman incelemesi)

`GS-FAKE-002` PR #10 `c998a41` ile `develop`a birleşmiştir; aşağıdaki 2026-11-01 `IN_REVIEW` satırları merge öncesi tarihsel kayıt olarak korunur. Backend v0.1, frontend v0.2 ve Fake Rover v0.2 provider kodu vardır. Survey backend/UI, Gazebo switch, full parity, panorama/RTK/modül/3B stream hâlâ açık; bu düzeltme Zeynep adına yeni uygulama/test iddiası değildir. Güncel ürün hedefi [TURAN Ground](../../docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md) içindedir.


Son güncelleme: 2026-11-01

- Ana sorumlu: Zeynep Çakır
- Genel durum: FAKE_SURVEY_V0_2_IN_REVIEW (backend v0.1 ve frontend v0.2 develop'ta)
- Güncel aşama: Fake/Gazebo provider period; partial physical platform `reported_present_unverified`, accepted physical Gateway/sensor/network endpoint yok. Tek RoverTransport ve Fake/Gazebo/Physical outward parity geçerli.
- Tamamlanan tasarım: Role onboarding, `CONTRACT_USAGE.md`, Fake Rover parity design ve canonical survey polygon/status/anomaly/route şemaları/örnekleri.
- Zeynep'in PR #2 çıktısı: Standalone Fake Rover v0.1 `navigate`, `stop`, `return_home` ve 5 outward topic'i işler; `1a14dc2` ile develop'ta. Survey topic ve senaryoları bu sürümde yoktur.
- GS-BACKEND-001 (PR #8, develop'ta `2af755f`): `ground_station/backend/` FastAPI v0.1. Tek `RoverTransport` (paho-mqtt) 8 inbound topic'e abone olur; komutlar canonical envelope ile kurulur, şemayla doğrulanır, registry QoS ve retain=false ile gönderilir; broker yoksa 503 (kuyruğa alınmaz). Gelen mesajlar: JSON, şema, rover_id, message_id dedupe, bayat retained kontrolü. Local-map ve WGS84 pose ayrı tutulur; WGS84 navigate 409. HTTP/WS arayüzü `ground_station/backend/README.md` içinde. Görev geçmişi yalnız bellekte. Gerçek uvicorn'da `/ws` için `websockets` bağımlılığı `a178dc9` ile eklendi.
- GS-FRONTEND-001 (feature/ground-station-frontend-screen): `ground_station/frontend/` React + TypeScript + Vite v0.2 ("Saha kontrol" koyu tema). Tarayıcı yalnız Vite (5173) ile konuşur, `/api` ve `/ws` backend'e (8000) aktarılır. 2D local_map haritası, rover yönü ve izi, seçili (kesik) ve gönderilen (dolu, rota çizgili) hedef, navigate/stop/return_home, aktif görev ve geçmiş, telemetri kutuları, reddedilen mesaj sayısı. Harita tıklaması komut göndermez. 10 vitest. Ayrıntı `ground_station/frontend/README.md`.
- GS-FAKE-002 (feature/ground-station-fake-survey): Fake Rover v0.2 `command/survey_area` alır; 0.5 m ızgara, 2 m şeritli kapsama rotası, deterministik senaryolar (`no_indication`, `repeated_anomaly`, `unreachable_island`; `--scenario`/`--seed` provider ayarı). `mission/survey_status`, `navigation/survey_route` (candidate, not safety certification) ve `perception/ground_anomalies` şemaya uygun yayınlanır; tekrar eden gözlem aynı `anomaly_id`'yi günceller, ilk gözlemde keep-out + route_revision 2. Kısmi bitiş `state: completed` + `phase: partial` (Oğuzhan teyidi bekleniyor).
- Sıradaki: GS-FAKE-002 PR review/merge; backend `survey_area` route'u ve frontend poligon/katmanlar; kalan Fake senaryoları (degraded, konum kaybı, gürültülü okuma, kopma); Gazebo provider geçiş denemesi.
- Engeller: Database, WGS84 harita kütüphanesi, 3D viewer (Three.js önerisi), point-cloud/map stream transport, WebRTC/RTSP ve broker/auth deployment TBD. Full Fake/Gazebo/Physical parity ve survey ekranı henüz uygulanmadı.
- Son doğrulama: 2026-11-01 Zeynep'in macOS'u: Fake Rover 16/16 pytest, canlı broker ile repeated_anomaly ve unreachable_island senaryoları. Gazebo/Physical test edilmedi.

Not: Zeynep Çakır documentation/setup work does not mean Zeynep completed the technical implementation. Baran 2026-10-16 itibarıyla AI/Perception alanındadır.
