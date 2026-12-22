# TURAN Ground — Kullanım Kılavuzu

Sürüm: W14 teslim (2026-12). Sahibi: Zeynep Çakır (Ground Station).
Bu kılavuz operatör ve sonraki geliştirici içindir: Ground Station'ı açmak, ekranı okumak, görev vermek, bir şey ters gittiğinde ne göreceğini bilmek.

> Önemli: Ekrandaki veriler bugün **simülasyondan** gelir (Fake Rover ya da Gazebo). Her panelin başlığında bir **kaynak etiketi** vardır: `FAKE`, `GAZEBO`, `FİZİKSEL`, `ÖRNEK`. Etiketi okumadan bir ekran görüntüsünü kanıt olarak kullanma. Ekrandaki **Durdur fiziksel E-stop değildir**; fiziksel rover için acil durdurma rover üstündeki E-stop'tur.

## 1. Ne nedir (bir bakışta)

```text
Tarayıcı (ekran, 5173) -> Backend (FastAPI, 8000) -> MQTT broker (mosquitto, 1883) -> Fake Rover | Gazebo Gateway | Fiziksel Gateway
Kamera: MediaMTX (WebRTC) -> tarayıcı doğrudan (MQTT'ye video girmez)
```

- **Ekran (frontend):** `ground_station/frontend`, React + Vite. Tarayıcı yalnız bununla konuşur.
- **Backend:** `ground_station/backend`, tek `RoverTransport` ile broker'a bağlanır; komutları şemaya göre doğrular, rover mesajlarını ekrana iletir, olay kaydını tutar.
- **Rover tarafı:** üç kaynaktan biri. Ekran ve backend kodu kaynağa göre **değişmez**; yalnız Gateway dosyası değişir (`GS_GATEWAY=fake|gazebo|physical`).

## 2. Kurulum (bir kez)

1. Araçlar. Mac: `brew install mosquitto uv node ffmpeg mediamtx`. Ubuntu: `uv` (astral.sh/uv), `sudo apt install mosquitto nodejs npm ffmpeg`. Windows: `winget install astral-sh.uv`, `winget install OpenJS.NodeJS.LTS`, `winget install EclipseFoundation.Mosquitto` (kamera isteğe bağlı: MediaMTX + `winget install Gyan.FFmpeg`).
2. Depo: `~/Projects/IKA` (develop dalı). Depo kökünde `.env` yoksa: `cp compatibility/env/zeynep.env.example .env`
3. Backend bağımlılıkları: `ground_station/backend` klasöründe `uv sync --locked`
4. Ekran bağımlılıkları: `ground_station/frontend` klasöründe `npm ci`

## 3. Başlatma (her seferinde)

### Kısa yol: tek komut, her bilgisayarda (Mac, Linux, Windows)

Depo kökünde (Mac/Linux Terminal, Windows PowerShell aynı komut):

| Ne | Komut |
|---|---|
| Fake Rover ile aç | `uv run --no-project python ground_station/tools/gs_start.py` |
| Sunum düzeni (şüpheli noktalı tarama, 2x hız, RTK varsa) | `uv run --no-project python ground_station/tools/gs_start.py --sunum` |
| Gazebo makinesinde ya da Gazebo'ya bağlanarak | `uv run --no-project python ground_station/tools/gs_start.py --gateway gazebo` (broker başka makinedeyse `--broker ADRES`) |
| Tüm testler | `uv run --no-project python ground_station/tools/gs_test.py` |

- `gs_start.py` broker'ı (yalnız Fake ve 127.0.0.1 ise), Fake Rover'ı, kamerayı (MediaMTX kuruluysa), backend'i ve ekranı açar, tarayıcıyı açar. Zaten açık olanı yeniden açmaz; 8000'de backend varsa onu kullanır (aynı rover için ikinci backend açılmaz). Gazebo'da ROS, Gazebo ya da Docker'a dokunmaz. Kapatma: aynı pencerede `Ctrl+C` (yalnız kendi açtıklarını kapatır). Her parçanın çıktısı `logs/gs_start/<parça>.log`.
- `gs_test.py` doğrulayıcıları, Fake Rover, backend ve ekran testlerini ve build'i sırayla çalıştırır, sonunda GEÇTİ/KALDI tablosu verir; ayrıntı `logs/gs_test/`. Broker açıksa MQTT testleri de koşar.
- İkisi de yalnız Python standart kitaplığını kullanır; `uv` ve `npm` yeterli.

### Uzun yol: parça parça (Mac)

Her satır ayrı bir Terminal sekmesinde. Yeni sekme önceki klasörde açılır; o yüzden tam yolla başla.

| Sıra | Ne | Klasör | Komut |
|---|---|---|---|
| 1 | Broker | herhangi | `$(brew --prefix)/sbin/mosquitto -p 1883 -v` ("Address already in use" = zaten açık, sorun değil) |
| 2 | Fake Rover | `~/Projects/IKA/ros2_ws/src/rover_mock/standalone` | `uv run --locked rover-mock --home 0,0` |
| 3 | Backend | `~/Projects/IKA/ground_station/backend` | `GS_GATEWAY=fake uv run --locked gs-backend` |
| 4 | Ekran | `~/Projects/IKA/ground_station/frontend` | `npm run dev`, sonra tarayıcıda `http://127.0.0.1:5173` |
| 5 (isteğe bağlı) | Kamera sunucusu | `~/Projects/IKA` | `mediamtx ground_station/video/mediamtx.yml` |
| 6 (isteğe bağlı) | Sahte kamera | `~/Projects/IKA/ros2_ws/src/rover_mock/standalone` | `uv run --locked --python 3.10 rover-mock-camera` |

- Kamera için `.env`'de ya da Gateway dosyasında `VIDEO_TRANSPORT=webrtc` olmalı.
- **Gazebo'ya geçmek:** 2 numarayı açma (Gazebo TURAN'da çalışır). `ground_station/gateways/gazebo.env.example` dosyasını `gazebo.env` olarak kopyala, `MQTT_HOST`'a TURAN'ın adresini yaz, backend'i `GS_GATEWAY=gazebo uv run --locked gs-backend` ile aç.
- **Fiziksel rover (W11 sonrası):** `physical.env.example` -> `physical.env`, değerleri Rover Core verir. Önce ön kontrol: depo kökünde `GS_GATEWAY=physical uv run --project ground_station/backend python ground_station/tools/gateway_check.py check` (hiç komut göndermez). Hareket komutları güvenlik kabulüne kadar kilitlidir (bkz. 7).
- Adresi boş bir Gateway dosyasıyla backend **açılmaz** ve nedenini yazar; adres tahmin edilmez.

Kapatma: her sekmede `Ctrl+C`.

## 4. Ekran turu

Üst çubuk: altı sekme, bağlantı zinciri ve saat.

- **Backend / Broker noktaları:** yeşil = bağlı, kırmızı = kopuk, `?` = bilinmiyor (backend yokken broker'ın durumu bilinemez).
- **`KAYNAK:` etiketi:** verinin nereden geldiği. Rover kendi `runtime_mode`'unu bildirince o geçerlidir; rover henüz duyulmadıysa Gateway dosyasının adı kullanılır; ikisi de yoksa `KAYNAK ?` yazar.
- **Gateway etiketi:** hangi Gateway dosyasına bağlı olunduğu (adresin ayrıntısı üzerine gelince görünür, şifre asla). Fiziksel uçta turuncu **"hareket kilitli"**.

Sekmeler:

| Sekme | Ne var |
|---|---|
| Operasyon | Tek ekranda her şey: rover kartı, hızlı komutlar, ön kamera + tespitler, 2B harita + görev komutları, 3B harita, görev durumu, katmanlar, uyarılar |
| Görev Planlama | Büyük harita, görev komutları, tarama paneli (şüpheli noktalar), görev listesi |
| 3B Harita | Canlı 3B harita (roverdan 5 sn'de bir, `mapping/cloud`) ya da kayıtlı renkli örnek bulut; 2B ile aynı katmanlar (alan, rota, iz, şüpheli noktalar). "Canlı" yanında harita yaşı yazar; 15 sn'den eskiyse "bayat" ve noktalar soluk. Boş görünen yer haritalanmamış demektir, güvenli değildir. **Ölç** düğmesi: haritada noktalara tıklayarak mesafe ve alan ölçer; **Alan çiz**: tarama alanının köşelerini 3B haritada seçer (aşağıda). Sağda Görev komutları |
| Modüller | Modül bilgisi (tanıma protokolü TBD) ve donanım teslim durumu (`config/hardware/bom.yaml`) |
| Veri & Raporlar | **Görev raporu** (PDF / CSV indir), tam olay kaydı (filtre, CSV indir), görev geçmişi, bag kayıtları (CSV/Excel) |
| Ayarlar | Bağlantı, Gateway, video, **veri kaynakları** listesi. Ayarlar ekrandan değiştirilmez |

3B haritada ölçme (**Ölç**, Operasyon ve 3B Harita sekmesinde):

- **Ölç**'e bas; sol üstte ölçüm kutusu açılır, fare artı imlecine döner. Haritada noktalara **tıkla** (sürüklemek yine görünümü döndürür).
- **Mesafe:** tıkladığın noktalardan geçen çizgi. Kutu: toplam uzunluk, son parça, yatay (üstten) uzunluk ve ilk ile son nokta arasındaki yükseklik farkı.
- **Alan:** en az 3 köşe. Kutu: üstten bakış alanı (m²), çevre ve köşe sayısı. Kenarlar kesişirse uyarır.
- Nokta, fareye en yakın harita noktasına oturur (sarı). Orada harita noktası yoksa z = 0 zeminine konur (gri) ve kutu bunu yazar.
- **Geri al** son noktayı siler, **Temizle** hepsini, **Kapat** aracı kapatır. Ölçüm yalnız ekrandadır: rovera bir şey gitmez, kaydedilmez. Canlı harita yenilense de noktalar yerinde kalır (aynı `map` çerçevesi).
- Canlı harita 0,2 m vokseldir: ölçüm de yaklaşık bu kadar hassastır.

3B haritada tarama alanı çizme (**Alan çiz**, Operasyon ve 3B Harita sekmesinde):

- **Alan çiz**'e bas; sol üstte turuncu kutu açılır. Haritada köşelere **tıkla** (sürüklemek görünümü döndürür). Köşe, ölçmedeki gibi en yakın harita noktasına ya da z = 0 zeminine oturur; yüksekliği atılır, 0,1 m'ye yuvarlanır.
- Çizim 2B haritadaki çizimle **aynıdır**: köşeler iki haritada da görünür, Görev komutları "Bölge Taraması"na geçer ve köşe sayısı ile alanı orada da yazar.
- Kutu köşe sayısını ve alanı yazar; eksik ya da kesişen kenar varsa söyler. **Geri al**, **Temizle**, **Kapat**.
- Çizmek **hiçbir şey göndermez**. Görev yalnız Görev komutları'ndaki "Görevi Oluştur ve Başlat" ile gider (3B Harita sekmesinin sağında da bu kutu var).

Panel etiketleri:

| Etiket | Anlamı |
|---|---|
| `FAKE · sim` | Fake Rover (yazılım simülasyonu, tek bilgisayar) |
| `GAZEBO · sim` | Gazebo simülasyonu (TURAN, `rover_gateway`) |
| `FİZİKSEL` | Fiziksel rover (`runtime_mode: real`) |
| `ÖRNEK` | Kayıtlı örnek dosya (3B panelde "örnek" seçilince; canlı 3B harita rover verisi gibi FAKE / GAZEBO / FİZİKSEL etiketi taşır) |
| `KAMERA …` | Kamera görüntüsünün kaynağı (Fake'te test görüntüsü) |
| `TESPİT …` | Kamera tespitlerinin kaynağı |

"yok" ya da "TBD" yazan kutular (RTK kalitesi, sıcaklık, panorama, duraklat, manuel kontrol vb.) sözleşmede alanı olmayan değerlerdir; ekran bunları uydurmaz.

## 5. Görev vermek

Harita tıklaması **komut göndermez**; yalnız seçer. Komut yalnız düğmeyle gider ve düğmeye çift basmak tek görev gönderir.

- **Noktaya git:** "Noktasal Git" sekmesi -> haritada hedefe tıkla -> "Hedefe Git".
- **Alan taraması:** "Bölge Taraması" sekmesi -> haritada köşelere tıkla (en az 3) -> "Görevi Başlat". Kendini kesen ya da 1 m²'den küçük alan gönderilmez (backend de reddeder: `POLYGON_INVALID`).
- **Sesli/yazılı istek:** "Sesli İstek" sekmesi -> konuş ya da yaz ("5'e 3'e git", "şu alanı tara" gibi) -> backend bir **taslak** yapar, haritada önizlenir -> yalnız "Onayla ve gönder" gönderir. Taslak 2 dakikada düşer. Sürüş komutları (ileri git, sola dön, hız, motor) ve güvenlik atlatma istekleri reddedilir; eksik koordinat tahmin edilmez.
- **Durdur:** görev sürerken her zaman çalışır, hiçbir kilit onu engellemez.
- **Eve dön:** rover'ın bildiği eve döner (ev tanımlı değilse rover reddeder).

**Fake Rover senaryoları** (Fake Rover'ı başlatırken `--scenario ...` ile seçilir, ekran bunu göndermez):

| Senaryo | Ne görürsün |
| --- | --- |
| `no_indication` (varsayılan) | Belirti yok, görev tamamlanır |
| `repeated_anomaly` | Ortada bir şüpheli nokta; etrafına yasak bölge konur, rota yenilenir |
| `unreachable_island` | Bir köşe ulaşılamaz; "kısmen bitti" |
| `noisy_duplicate` | Aynı mesaj iki kez gelir (backend kopyayı atar), bir kerelik sahte okuma 6 sn sonra listeden çıkar |
| `degraded_detector` | Alanın ortasında dedektör bozuk: rover kartında "Dedektör bozuk ölçüyor", sonuç "kısmen bitti", "Düşük kaliteli taranan alan" dolu |
| `localization_loss` | %40'ta konum kaybı: rover durur, kartta "Konum kaybı", sonra rota yenilenir ve devam eder |

Bağlantı kopması için Fake Rover'ı kapatıp aç; iptal için "Durdur".

Tarama sonucu dili: yalnız **"şüpheli"** (suspected hazard) ve **"belirti yok"** (scanned, no indication). Ekran hiçbir alana "güvenli" demez; taranmış olmak o alanın tehlikesiz olduğu anlamına gelmez.

## 6. Bir şey koptuğunda ne görürsün

| Olay | Ekranda | Ne yapmalı |
|---|---|---|
| Rover sustu | Rover kartında "Bağlantı · N sn" turuncu; 10 sn sonra olay kaydında "Rover'dan 10 sn'dir veri gelmiyor" | Rover/Gateway açık mı, `ROVER_ID` aynı mı bak. Geri gelince "veri yeniden geliyor (N sn kesinti)" |
| Rover yeniden başladı, görevi unuttu | Rover 5 sn boşta (idle) kalıp görevden söz etmezse görev "sonuç gelmedi" olur ve aktif görünmez; olay kaydında uyarı | Gerekirse görevi yeniden gönder |
| Komuta yanıt yok | 10 sn sonra görevde "yanıt yok" rozeti ve uyarı | Rover açık mı, `rover_id` ve broker doğru mu. Görev aktif kalır, Durdur kullanılabilir |
| Broker koptu | Üst çubukta Broker kırmızı, olay "Broker bağlantısı koptu" | Komutlar **bekletilmez**, hemen reddedilir (`BROKER_DISCONNECTED`). Broker açılınca backend en geç ~10 sn'de kendiliğinden bağlanır |
| Backend kapandı | Üst çubukta Backend kırmızı, Broker `?`; olay "Ekran ile backend arasındaki bağlantı koptu" | Backend'i yeniden aç; ekran 2 sn'de bir dener ve kendiliğinden bağlanır, listeyi yeniler |
| Kamera yayını yok | Kamera panelinde "Kamera yayını yok, 2 sn'de bir yeniden deneniyor" | MediaMTX ve kamera yayıncısı açık mı. Geri gelince görüntü kendiliğinden döner |
| Fiziksel uçta hareket | "Fiziksel hareket kilitli" hatası (`PHYSICAL_MOTION_BLOCKED`) | Beklenen davranış: güvenlik kabulüne kadar yalnız Durdur gider |
| WGS84 hedefi | `GNSS_FIX_LOW` / `WGS84_DISABLED` | Sözleşmede RTK fix alanı yok; mutlak konum kapalı, local_map kullan |

Bu davranışların ekran kaydı: `ground_station/tools/gs_screen_record.py` (EXP_GCS_008), bkz. `DEMO_PAKETI.md`.

## 7. Fiziksel rover kuralı

- Gateway adı `physical` ile başlıyorsa ya da rover `runtime_mode: real` bildiriyorsa git / tara / eve dön ve onaylı taslaklar Ground Station'da **reddedilir** (409). Durdur serbesttir.
- Kilit yalnız elektrik/araç güvenlik kabulünden sonra, kabukta `GS_PHYSICAL_MOTION=allowed` ile açılır (dosyaya yazılmaz).
- "Yanıt yok" uyarısı varsayılan 10 sn sonra gelir. Gazebo gibi yavaş bir roverda yanlış alarm olursa `.env`'e `GS_NO_ANSWER_S=25` yaz (3–120 sn), backend'i yeniden başlat.
- Backend'de giriş/yetki yok. Bu yüzden yalnız bu bilgisayarda dinler; `GS_HTTP_HOST` başka bir adres olursa açılmaz. Bilerek açmak gerekirse kabukta `GS_HTTP_REMOTE=allowed` (dosyaya yazılmaz) ve yalnız kapalı ağda.
- Bu kilit rover tarafındaki güvenlik kapılarının yerine geçmez; ek bir kilittir.

## 8. Kanıt toplamak

- **Olay kaydı:** "Veri & Raporlar" -> "İndir" (CSV). Her satırda `source` sütunu var (`fake` / `gazebo` / `physical` / `unknown`, ekranın kendi satırları `ekran`). Backend ayrıca `ground_station/backend/logs/events.jsonl` dosyasına yazar (git dışı).
- **Görev raporu:** "Veri & Raporlar" -> "Görev raporu" kutusunda görevi seç (en üstte sürmekte olan ya da en yeni görev), **PDF indir** ya da **CSV indir**. Rapor şunları içerir: künye (rapor zamanı UTC, veri kaynağı/mod, Gateway, harita çerçevesi `map`, coğrafi referans durumu, yazılım sürümü ve git revizyonu, MQTT/şema sürümü), görev özeti (durum, ilerleme, süre, Türkçe başarısızlık nedeni), komut ayrıntısı (hedef ya da tarama köşeleri, alan, çevre), tarama sonucu (alanlar m², şüpheli bölge sayısı), şüpheli noktalar (aday; rover listesinden çıkanlar da), rota revizyonları (rover rotayı kaç kez yeniden planladı, her birinin uzunluğu), şüpheli nokta geçmişi (ilk bildirim, güven değişimleri, listeden çıkma/dönme; tamamı veritabanında saklanır, raporda özeti) ve o görevin olayları. Her raporda "Rover kanıtı arazi temizleme sertifikası değildir." cümlesi vardır. Görevler ve olaylar veritabanı dosyasında (`ground_station/backend/logs/missions.sqlite3`) saklanır: backend yeniden başlasa da görev listesi ve eski görevlerin raporu yerindedir. Boş bir geçmişle başlamak için backend'i kapat, dosyayı masaüstüne taşı (`mv ground_station/backend/logs/missions.sqlite3 ~/Desktop/`). CSV Excel'de Türkçe harflerle açılır; her satırın ilk sütunu bölüm adıdır.
- **Bag kayıtları:** `~/ika_bags` altındaki rosbag'ler "Veri & Raporlar"da listelenir; CSV/Excel'e çevirmek: `ground_station/tools/bag_to_csv.py`.
- **Ölçümler:** `tools/gs_e2e_check.py` (EXP_GCS_006), `tools/gcs_latency.py` (EXP_GCS_004/005), `tools/gateway_check.py` (EXP_GCS_007), `tools/gs_screen_record.py` (EXP_GCS_008). Sonuçlar `workspaces/ground_station/experiments/`.

### TURAN günü (Gazebo tekrarları, tek komut)

Gazebo + `rover_gateway` çalışan bir makine açıkken (TURAN ya da Oğuzhan'ın bilgisayarı), Mac'te:

1. `ground_station/gateways/gazebo.env` dolu olsun (`MQTT_HOST` = o makinenin adresi, `ROVER_ID` = simülasyondaki rover).
2. Her zamanki backend'i kapat (Ctrl+C). Aynı rover için iki backend birbirini broker'dan düşürür; araç 8000'de backend görürse durur.
3. Depo kökünde: `uv run --project ground_station/backend python ground_station/tools/turan_day.py`
4. Sonunda bir tablo ve "Önerilen ayar: `GS_NO_ANSWER_S=...`" yazar. Sonuçlar `workspaces/ground_station/experiments/raw/turan_day_gazebo_<tarih>/` altında.

Araç TURAN'da hiçbir şeyi durdurmaz, yeniden başlatmaz, ayarını değiştirmez; yalnız küçük simülasyon komutları gönderir (her biri yanıt gelince durdurulur).

## 9. Sık sorunlar

| Belirti | Neden / çözüm |
|---|---|
| `localhost` ile broker'a bağlanmıyor | Mac'te `MQTT_HOST=127.0.0.1` kullan |
| `brew services start mosquitto` error 5 | Broker'ı ayrı sekmede elle aç (3. bölüm, 1. satır) |
| Fake Rover "No .env found" | Depo kökünde `.env` yok: `cp compatibility/env/zeynep.env.example .env` |
| Aynı rover iki kez açık, mesajlar karışık | `ps aux | grep rover-mock`, fazlasını kapat |
| Ekran açılıyor ama hep "Backend ?" | Backend sekmesi kapalı ya da 8000 portu başka bir şeyde |
| Kamera siyah | `VIDEO_TRANSPORT=webrtc` değil, MediaMTX ya da sahte kamera kapalı |
| 3B harita "canlı harita bekleniyor" | Rover haritayı 5 sn'de bir gönderir: Fake Rover açık mı (`--no-live-map` verilmedi mi), Gazebo'da ağ geçidi açık mı? "sözleşmede mapping_cloud yok" yazıyorsa backend eski: depoyu güncelle, backend'i yeniden başlat |
| 3B harita "bayat" | Son harita 15 sn'den eski: rover kapandı ya da harita göndermiyor; ekran son haritayı soluk gösterir |
| 3B örnek bulut boş | `GS_CLOUD_DIR` örnek klasörü yok |

## 10. Geliştirici notları

- RTK ve harita bağı (W12 hazırlığı, MQTT 1.3.0 önerisi): Fake Rover'ı `--wgs84 41.0082,28.9784 --rtk fixed` ile başlatırsan Rover kartında "RTK fixed ±0,02 m" ve "harita farkı", 2B haritada yeşil "RTK" halkası görünür. `--rtk-offset 0.8,0.5` RTK'yı bilerek 0,94 m kaydırır: halka turuncu olur (0,5 m üstü). `--rtk float` ya da `single` ile halka çıkmaz, mutlak konum gizlenir. "Uydu hazır" uydu resmi demek değildir: resim için çevrimdışı harita kaynağı kararı bekleniyor. WGS84 hedef göndermek kapalıdır.
- Testler: backend `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 uv run --locked pytest -q` (`ground_station/backend`), Fake Rover `uv run --locked pytest -q` (`ros2_ws/src/rover_mock/standalone`), ekran `npx vitest run` + `npm run build` (`ground_station/frontend`).
- HTTP şeması: `ground_station/backend/openapi.json` (rota değişince `uv run --locked python -m gs_backend.schema_export`). UI sözleşmesi dondu: `ground_station/UI_CONTRACT_FREEZE.md`.
- Teslim özeti, metrikler ve açık hatalar: `ground_station/TESLIM.md`. Demo kanıtları ve kaynakları: `ground_station/DEMO_PAKETI.md`.
