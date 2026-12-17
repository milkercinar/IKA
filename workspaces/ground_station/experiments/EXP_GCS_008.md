# EXP_GCS_008 — Bağlantı kopması ve operatör görünürlüğü, ekran kaydı (Fake Rover, tek bilgisayar)

## Deney Başlığı

deadlines.pdf Ground W13 ikinci satırı: "Bağlantı kopması ve operatör görünürlüğü testlerinin ekran kaydını sakla", W14 birinci satırı: kaynakları açık etiketle. `ground_station/tools/gs_screen_record.py` kendi mosquitto'sunu, Fake Rover'ını, backend'ini (`GS_GATEWAY=fake-record`) ve Vite ekranını boş portlarda açar; tarayıcıda ekranı açıp her adımı alt yazıyla kaydeder ve beklenen durumu **ekranın kendisinden** (üst çubuk bağlantı noktaları, kaynak etiketi, olay kaydı metni) okur.

## Hipotez

Eşikler koşudan önce aracın içinde sabitlendi (2026-12-03; geçici, ekip hedefi değil):

1. S0: Rover verisi gelir, Broker yeşil ve üst çubukta `KAYNAK: FAKE` görünür (≤ 45 s, ilk koşuda kurulum dahil).
2. S1: Hedefe git görevi rovera ulaşır (202, durum `running`/`accepted`, ≤ 10 s).
3. S2: Fake Rover öldürülünce ekranda "veri gelmiyor" olayı görünür (≤ 16 s; backend 10 s sessizlikte yazar).
4. S3: Rover yeniden açılınca "yeniden geliyor" görünür (≤ 25 s). S3b (H1 düzeltmesinden sonra eklendi): yeniden başlayan rover görevi unuttuğu için eski görev ekranda artık aktif görünmez (≤ 12 s; backend 5 s idle sonra işaretler).
5. S4: Broker öldürülünce üst çubukta Broker kırmızı (≤ 6 s); komut bekletilmeden 503 `BROKER_DISCONNECTED`.
6. S5: Broker aynı portta açılınca üst çubuk kendiliğinden yeşil (≤ 20 s).
7. S6: Backend öldürülünce üst çubukta Backend kırmızı, Broker `?` (≤ 6 s).
8. S7: Backend açılınca ekran yeniden bağlanır, kaynak yine FAKE (≤ 30 s).
9. S8: Olay kaydındaki her satırın kaynağı `fake`.

## Ortam

- Experiment ID: EXP_GCS_008
- Tarih/saat: 2026-12-03 00:57 (yerel)
- Araştırmacı: Zeynep Çakır (araç ve betik), insan sahibi Zeynep Çakır (Mac'te koşturdu)
- Git commit / branch: `develop` `8a4e467` üstüne `feature/gs-h1-orphaned-mission` (commit öncesi)
- Host: macOS 27.0.1, arm64, Python 3.10.22; broker, Fake Rover, backend, ekran ve tarayıcı aynı bilgisayarda
- Broker: mosquitto version 2.1.2 (geçici yapılandırma, rastgele boş port, kimliksiz, yalnız 127.0.0.1)
- Tarayıcı: Playwright Chromium (playwright 1.65.3) (başsız, 1440×900); video: ffmpeg version 9.1, saniyede 4 kare ekran görüntüsünden H.264
- Rover: Fake Rover (`rover-mock --home 0,0`, `runtime_mode fake`); backend `VIDEO_TRANSPORT=TBD`
- Testler: backend 207 passed; frontend 104 passed + build.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: Fake (L0)

## Yöntem

Depo kökünden: `uv run --project ground_station/backend --locked --with playwright==1.65.3 python ground_station/tools/gs_screen_record.py --out-dir ~/Desktop/TURAN_Ground_teslim/kayit`. Süreçler kendi süreç gruplarında açılır ve SIGKILL ile aniden kapatılır (kesinti benzetimi). Ham sonuç: `raw/EXP_GCS_008_results.jsonl`, olay kaydı: `raw/EXP_GCS_008_olay_kaydi.csv`. Video (`kayit.mp4` 1.0 MB) ve adım resimleri (S0_hazirlik.png, S1_gorev.png, S2_rover_kapandi.png, S3_rover_geri.png, S4_broker_kapandi.png, S5_broker_geri.png, S6_backend_kapandi.png, S7_backend_geri.png, S8_kayit.png) boyut yüzünden git'e girmez; teslim klasöründe ve proje dosyalarında saklanır.

## Sonuç

| No | Kontrol | Sonuç | Ayrıntı |
|---|---|---|---|
| S0 | Rover verisi geldi, broker bağlı, ekranda 'KAYNAK: FAKE' etiketi | GEÇTİ | 0.7 sn, etiket fake |
| S1 | Görev rovera ulaştı ve ekranda görünüyor | GEÇTİ | HTTP 202, durum running |
| S2 | Rover sessizliği ekranda (olay kaydı) görünüyor | GEÇTİ | 10.3 sn |
| S3 | Rover dönüşü ekranda görünüyor | GEÇTİ | 0.8 sn |
| S3b | Unutulan görev ekranda artık aktif değil (H1) | GEÇTİ | 5.6 sn |
| S4a | Üst çubukta Broker kırmızı | GEÇTİ | 0.3 sn |
| S4b | Broker yokken komut bekletilmeden reddedildi (503) | GEÇTİ | HTTP 503 BROKER_DISCONNECTED |
| S5 | Broker kendiliğinden geri geldi, üst çubuk yeşil | GEÇTİ | 1.3 sn |
| S6 | Üst çubukta Backend kırmızı, Broker bilinmiyor (?) | GEÇTİ | 0.3 sn |
| S7 | Ekran backend'e yeniden bağlandı, kaynak yine FAKE | GEÇTİ | 0.9 sn |
| S8 | Olay kaydındaki her satırda kaynak 'fake' | GEÇTİ | 20 olay, kaynaklar fake |

Genel: PASSED, 11/11 kontrol geçti (S0–S8 ve H1 için S3b: rover, broker ve backend kesintisi ve dönüşü ekranda görüldü, unutulan görev aktif kalmadı).

## Bulgular

- H1 (ilk koşu, 2026-12-02, PR #58, 10/10): S3'te Fake Rover yeniden açıldığında görevi unutuyordu (rover kartı "Beklemede"), ama Ground Station'ın görev durumu paneli eski görevi "running" göstermeye devam ediyordu.
- Düzeltme (GS-H1-ORPHANED-001): rover 5 s `idle` bildirip görevden söz etmezse backend görevi `orphaned_after_s` notuyla işaretler, olay kaydına uyarı yazar, ekran görevi "sonuç gelmedi" gösterir ve aktif saymaz. Bu sayfadaki sonuç düzeltmeden sonraki koşudur; S3b bunu ekrandan denetler.

## Yorum ve sınırlar

- Operatör her kesintiyi ve dönüşü ekranda görebiliyor; backend kapalıyken ekran broker'ı "bilinmiyor" gösteriyor (eski değeri yeşil bırakmıyor). Kaynak etiketi kesintilerden sonra da doğru.
- Tek bilgisayar, Fake Rover: gerçek ağ kesintisi (Wi-Fi/Tailscale), Gazebo ve fiziksel rover bu deneyin kapsamı dışında; aynı araç Gazebo'da `GS_GATEWAY=gazebo` ile tekrarlanacak.

## Tekrar koşu 2026-12-17 (GS-MISSION-DB-001, TESLIM H3)

Yeni kontrol, koşudan önce araca eklendi: **S7b** — yeniden açılan backend S1 görevini veritabanından hatırlar (`GET /api/missions`'ta var) ve hâlâ aktif saymaz (`orphaned_after_s` notu korunur, ekranda "Aktif görev yok"). Araç artık backend'e kendi geçici veritabanını verir (`GS_DB=<geçici klasör>/missions.sqlite3`), kayıt operatörün geçmişine karışmaz. Diğer eşikler değişmedi.

- Ortam: bulut Linux (Ubuntu 24.04, x86_64), Python 3.10, mosquitto 2.0.18, Google Chrome (başsız, `--browser-path /usr/bin/google-chrome`), ffmpeg 6.1.1; develop `8cfef90` üstüne `feature/gs-mission-db` (commit öncesi). Mac koşusunun sonucu PR açıklamasında.
- Ham sonuç: `raw/EXP_GCS_008_db_results.jsonl`.

| No | Kontrol | Sonuç | Ayrıntı |
|---|---|---|---|
| S0 | Rover verisi geldi, broker bağlı, ekranda 'KAYNAK: FAKE' etiketi | GEÇTİ | 0.4 sn, etiket fake |
| S1 | Görev rovera ulaştı ve ekranda görünüyor | GEÇTİ | HTTP 202, durum running |
| S2 | Rover sessizliği ekranda (olay kaydı) görünüyor | GEÇTİ | 10.1 sn |
| S3 | Rover dönüşü ekranda görünüyor | GEÇTİ | 0.4 sn |
| S3b | Unutulan görev ekranda artık aktif değil (H1) | GEÇTİ | 5.5 sn |
| S4a | Üst çubukta Broker kırmızı | GEÇTİ | 0.1 sn |
| S4b | Broker yokken komut bekletilmeden reddedildi (503) | GEÇTİ | HTTP 503 BROKER_DISCONNECTED |
| S5 | Broker kendiliğinden geri geldi, üst çubuk yeşil | GEÇTİ | 1.6 sn |
| S6 | Üst çubukta Backend kırmızı, Broker bilinmiyor (?) | GEÇTİ | 0.1 sn |
| S7 | Ekran backend'e yeniden bağlandı, kaynak yine FAKE | GEÇTİ | 0.8 sn |
| S7b | Yeniden açılan backend görevi veritabanından hatırlıyor, aktif saymıyor (H3) | GEÇTİ | görev var, durum running |
| S8 | Olay kaydındaki her satırda kaynak 'fake' | GEÇTİ | 22 olay, kaynaklar fake |

Genel: PASSED, 12/12 kontrol geçti. Backend öldürülüp aynı portta açıldığında görev listesi boşalmadı (H3 kapandı); H1 notu da veritabanından geri geldiği için görev aktif görünmedi.
