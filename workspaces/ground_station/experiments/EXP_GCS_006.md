# EXP_GCS_006 — Ground Station uçtan uca demo, kullanıcı hata durumları ve video taşıması (Fake Rover, tek bilgisayar)

## Deney Başlığı

W09 (deadlines.pdf, Ground Station ikinci satır): "Uçtan uca simülasyon demo, kullanıcı hata durumları ve video taşımasını doğrula." `ground_station/tools/gs_e2e_check.py` operatör gibi yalnız backend HTTP API'sini kullanır ve cevabı API'den, rover özetinden ve olay kaydından okur; yandan broker'ı dinleyip Ground Station'dan gerçekten ne çıktığını sayar. Video aşamasında akış, tarayıcının yaptığı gibi WebRTC (WHEP) ile aiortc kullanılarak gerçekten oynatılır.

## Hipotez

Eşikler koşudan önce aracın içinde sabitlendi (2026-12-02; geçici, ekip hedefi değil):

1. Demo: bağlantı, noktaya git (hedefe ±0.5 m), 24 m² tarama (rota + şüpheli nokta + son durum), yazılı istek -> taslak -> onay -> görev, durdur -> `cancelled` ≤ 2000 ms, eve dön (eve ±0.5 m) ve olay kaydı uçtan uca çalışır; MQTT'de yalnız sözleşme konuları vardır ve en büyük mesaj ≤ 64 KiB'dir (video MQTT'ye girmez).
2. Kullanıcı hataları: her biri anlaşılır bir kodla reddedilir ve broker'a hiçbir komut gitmez; aynı taslak iki kez onaylansa da tek komut gider; roverın reddi nedeniyle ekranda görünür.
3. Rover kapalı: ≤ 15 s'de "veri gelmiyor" uyarısı; giden komuta ≤ 14 s'de "yanıt yok"; rover dönünce komutlar yine yanıtlanır.
4. Broker kapalı: ≤ 5 s'de backend "bağlı değil" der, komut 503 ile reddedilir ve bekletilmez; broker dönünce ≤ 20 s'de bağlantı ve rover verisi geri gelir, bekleyen taslak onaylanabilir.
5. Video: backend yalnız adresi verir; RTSP akışı H.264; WebRTC ile ≥ 8 fps oynatılır; kamera ya da MediaMTX kapanınca akış kesilir, kontrol bağlantısı etkilenmez; açılınca ≤ 15 s'de kendiliğinden döner ve yine oynatılır.

## Ortam

- Experiment ID: EXP_GCS_006
- Tarih/saat: 2026-12-02 22:59 (yerel)
- Araştırmacı: Zeynep Çakır (araç ve betik), insan sahibi Zeynep Çakır (Mac'te koşturdu)
- Git commit / branch: `develop` `1bcf6ec` üstüne `feature/gs-e2e-demo` (commit öncesi)
- Host: macOS 27.0.1, arm64, Python 3.10.22; rover, broker, backend, MediaMTX, sahte kamera ve ölçüm aynı bilgisayarda
- Broker: 1796241551: mosquitto version 2.1.2 terminating, port 1884 (`set_tcp_nodelay true`); backend 127.0.0.1:8010, `GS_EVENT_LOG=off`, `VIDEO_TRANSPORT=webrtc`
- Video: MediaMTX v1.21.4-dirty (`ground_station/video/mediamtx.yml`), ffmpeg version 9.1, `rover-mock-camera` (test görüntüsü 1280×720, 15 fps); WebRTC oynatıcı aiortc 1.9.0
- Fake Rover: `rover-mock --home 0,0 --scenario repeated_anomaly` (seed 42, gerçek zaman)
- MQTT sözleşmesi 1.1.0, payload 1.0.0

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: Fake (L0)

## Sonuç

Genel: **PASSED**, 46/46 kontrol geçti (uçtan uca demo 12/12, kullanıcı hataları 12/12, rover kesintisi 5/5, broker kesintisi 7/7, video 10/10).

| Aşama | No | Kontrol | Sonuç | Ayrıntı |
|---|---|---|---|---|
| Uçtan uca demo | D1 | Backend açık, broker bağlı | GEÇTİ | rover_id ika-dev-zeynep, sözleşme 1.1.0 |
| Uçtan uca demo | D2 | Rover verisi ekranda (taze durum mesajı) | GEÇTİ | 0.0 s, mod fake |
| Uçtan uca demo | D3 | Noktaya git (2, 1) tamamlandı ve rover hedefte | GEÇTİ | HTTP 202, durum completed, 4.4 s, konum (1.819, 0.909) |
| Uçtan uca demo | D4 | Alan taraması kabul edildi (24 m²) | GEÇTİ | HTTP 202 |
| Uçtan uca demo | D5 | Tarama rotası ve şüpheli nokta ekranda | GEÇTİ | şüpheli nokta 1 (1. s), rota var |
| Uçtan uca demo | D6 | Tarama son durumu geldi (completed/partial) | GEÇTİ | completed, %100, şüpheli bölge 1, 33 s |
| Uçtan uca demo | D7 | Tespit mesajları geliyor (kamera kutuları) | GEÇTİ |  |
| Uçtan uca demo | D8 | Yazılı/sesli istek -> taslak -> onay -> görev tamamlandı | GEÇTİ | taslak Yerel haritada x=1 m, y=2 m noktasına git., onay HTTP 202, durum completed |
| Uçtan uca demo | D9 | Durdur: giden görev iptal oldu | GEÇTİ | durdur -> cancelled 7 ms (sınır 2000) |
| Uçtan uca demo | D10 | Eve dön tamamlandı, rover evde | GEÇTİ | durum completed, 4.2 s, konum (0.137, 0.275) |
| Uçtan uca demo | D11 | Olay kaydı demo adımlarını yazdı | GEÇTİ | eksik: yok |
| Uçtan uca demo | D12 | MQTT'de video yok: yalnız sözleşme konuları, küçük mesajlar | GEÇTİ | 12 konu, en büyük mesaj 788 B (sınır 65536), sözleşme dışı: yok |
| Kullanıcı hataları | E1 | Kesişen (papyon) alan reddedildi | GEÇTİ | HTTP 422 POLYGON_INVALID, broker'a giden komut: 0 |
| Kullanıcı hataları | E2 | 1 m²'den küçük alan reddedildi | GEÇTİ | HTTP 422 POLYGON_INVALID, broker'a giden komut: 0 |
| Kullanıcı hataları | E3 | 2 köşeli alan reddedildi | GEÇTİ | HTTP 422 SCHEMA_INVALID, broker'a giden komut: 0 |
| Kullanıcı hataları | E4 | WGS84 (GPS) hedefi reddedildi (RTK fix yok) | GEÇTİ | HTTP 409 GNSS_FIX_LOW, broker'a giden komut: 0 |
| Kullanıcı hataları | E5 | Eksik hedef (y yok) reddedildi | GEÇTİ | HTTP 422 SCHEMA_INVALID, broker'a giden komut: 0 |
| Kullanıcı hataları | E6 | Sesli sürüş komutu ('ileri git 2 metre') reddedildi | GEÇTİ | taslak rejected: Ground Station motoru, hızı veya yönü doğrudan sürmez. Bir hedef nokta; onay HTTP 409, broker'a giden komut: 0 |
| Kullanıcı hataları | E7 | Güvenlik atlatma ('engeli yok say') reddedildi | GEÇTİ | taslak rejected: E-stop, Nav2 ya da engel güvenliği sesle/yazıyla kapatılamaz veya atla; onay HTTP 409, broker'a giden komut: 0 |
| Kullanıcı hataları | E8 | Koordinatsız 'noktaya git' tahmin edilmedi | GEÇTİ | taslak needs_input: Hedefin x ve y değerini metre olarak söyleyin (ör. 'x 5 y 3 noktasına ; onay HTTP 409, broker'a giden komut: 0 |
| Kullanıcı hataları | E9 | Aynı taslak iki kez onaylanınca tek komut gitti | GEÇTİ | 1. onay 202, 2. onay 409 DRAFT_ALREADY_DECIDED, giden 1 |
| Kullanıcı hataları | E10 | Reddedilen taslak sonradan onaylanamadı | GEÇTİ | ret 200, onay 409 DRAFT_ALREADY_DECIDED, broker'a giden komut: 0 |
| Kullanıcı hataları | E11 | Olmayan taslak: 404 | GEÇTİ | HTTP 404 |
| Kullanıcı hataları | E12 | Rover'ın reddi (3000 m² alan) ekranda nedeniyle görünüyor | GEÇTİ | durum failed, kod SURVEY_AREA_OUT_OF_FAKE_LIMITS, olay: Görev 3e6f8c4a: başarısız (SURVEY_AREA_OUT_OF_FAKE_LIMITS) |
| Rover kapalı | R1 | Rover susunca 'veri gelmiyor' uyarısı | GEÇTİ | 8.7 s (sınır 15) |
| Rover kapalı | R2 | Kapalı rovera komut: gönderildi ama 'yanıt yok' uyarısı çıktı | GEÇTİ | HTTP 202, giden 1, uyarı 10.7 s (sınır 14), görev hâlâ aktif: True |
| Rover geri | R3 | Rover geri gelince 'veri yeniden geliyor' | GEÇTİ | 0.0 s |
| Rover geri | R4 | Yeni komut yine yanıtlandı | GEÇTİ | 7 ms |
| Rover geri | R5 | Yanıtsız eski görev artık aktif sayılmıyor | GEÇTİ | eski görev: durum None, yerine 54abc0f2 |
| Broker kapalı | B1 | Broker kapanınca backend 'bağlı değil' diyor | GEÇTİ | 0.0 s |
| Broker kapalı | B2 | Olay kaydında 'broker bağlantısı koptu' | GEÇTİ |  |
| Broker kapalı | B3 | Komut 503 ile reddedildi, bekletilmedi | GEÇTİ | HTTP 503 BROKER_DISCONNECTED |
| Broker kapalı | B4 | Taslak onayı 503; taslak yeniden onaylanabilir kaldı | GEÇTİ | oluştur 201, onay 503 BROKER_DISCONNECTED |
| Broker geri | B5 | Broker geri gelince backend kendiliğinden bağlandı | GEÇTİ | 0.4 s |
| Broker geri | B6 | Rover verisi yeniden ekranda | GEÇTİ | 0.0 s (sınır 20) |
| Broker geri | B7 | Kesintide bekleyen taslak şimdi onaylanıp gitti | GEÇTİ | HTTP 202 |
| Video | V1 | Backend yalnız video adresini veriyor (WebRTC) | GEÇTİ | webrtc http://127.0.0.1:8889/front/whep |
| Video | V2 | Kamera yayını MediaMTX'te (RTSP) | GEÇTİ | h264 1280x720 15/1 |
| Video | V3 | WebRTC (WHEP) ile görüntü oynatıldı, tarayıcının yaptığı gibi | GEÇTİ | ilk kare 5.8 s, 1280x720, 15.2 fps (en az 8) |
| Video kesintisi | K1 | Kamera kapanınca yayın yok | GEÇTİ | 0.0 s |
| Video kesintisi | K2 | Video kesintisi kontrolü etkilemedi (rover verisi taze, broker bağlı) | GEÇTİ |  |
| Video geri | K3 | Kamera açılınca yayın kendiliğinden döndü, WebRTC yine oynuyor | GEÇTİ | 2.3 s (sınır 15); 15.5 fps |
| Video kesintisi | S1 | MediaMTX kapanınca yayın yok | GEÇTİ | 0.0 s |
| Video kesintisi | S2 | WHEP ucu kapalı (ekran 'kamera yayını yok' der) | GEÇTİ | HTTP None |
| Video kesintisi | S3 | Video kesintisi kontrolü etkilemedi (rover verisi taze, broker bağlı) | GEÇTİ |  |
| Video geri | S4 | MediaMTX açılınca yayın kendiliğinden döndü, WebRTC yine oynuyor | GEÇTİ | 3.9 s (sınır 15); 15.0 fps |

Toplam: 46/46 geçti

Öne çıkan sayılar: durdur -> cancelled 7 ms; rover kapalıyken "yanıt yok" uyarısı (HTTP 202, giden 1, uyarı 10.7 s (sınır 14), görev hâlâ aktif: True); en büyük MQTT mesajı 788 B; WebRTC: ilk kare 5.8 s, 1280x720, 15.2 fps (en az 8); kamera dönüşü 2.3 s, MediaMTX dönüşü 3.9 s.

- Ham çıktı: `workspaces/ground_station/experiments/raw/EXP_GCS_006_results.jsonl`.
- Bu görevde bulunup kapatılan açıklar: kesişen/1 m²'den küçük alan backend'de reddedilmiyordu (artık `422 POLYGON_INVALID`); kapalı rovera giden komut sonsuza kadar "gönderildi" kalıyordu (artık 10 s sonra "yanıt yok"); düğmeye çift basış iki görev gönderebiliyordu (artık istek bitene kadar kilitli, Durdur hariç); "engeli yok say" sesli isteği yalnız "anlaşılmadı" diye reddediliyordu (artık güvenlik atlatma olarak); sahte kamera `kill` ile durunca ffmpeg arkada yayına devam ediyordu (artık birlikte durur).
- Tek bilgisayar, Fake Rover (L0) kanıtıdır; Tailscale/saha ağı, Gazebo Gateway ve fiziksel rover dahil değildir. Güvenlik veya temizlik iddiası yoktur; şüpheli nokta yalnız adaydır.
- Sonraki adım: TURAN uyanınca aynı araçla Gazebo koşusu (`MQTT_HOST` TURAN; video aşamaları Gazebo kamera RTSP yayıncısı gelince).
