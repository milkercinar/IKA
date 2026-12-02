# EXP_GCS_007 — Ground Station Gateway adres ayarı provası (TLS + şifreli broker, Fake Rover, tek bilgisayar)

## Deney Başlığı

W10 (deadlines.pdf, Ground Station): "Fiziksel Gateway'e geçiş için endpoint konfigürasyonu; UI contract değişmesin." `ground_station/tools/gateway_check.py rehearsal` kendi mosquitto'sunu iki dinleyiciyle açar: rover tarafı için yalnız 127.0.0.1'de düz dinleyici (gerçek roverda `rover_gateway`, burada Fake Rover) ve Ground Station için TLS (deney için üretilen CA) + kullanıcı/şifre isteyen dinleyici. Gerçek backend'i farklı Gateway uç dosyalarıyla (`GS_GATEWAY=<ad>`) yeniden açar ve her birini yalnız HTTP API üzerinden denetler; yandaki dinleyici rovera gerçekten hangi komutların ulaştığını sayar.

## Hipotez

Eşikler koşudan önce aracın içinde sabitlendi (2026-12-02; geçici, ekip hedefi değil):

1. Yalnız uç dosyası değişerek backend düz (fake) ve TLS + şifreli (physical) broker'a bağlanır, aynı roverı ≤ 12 s'de ekrana getirir; kod değişmez.
2. Fiziksel uçta navigate, survey, return_home ve onaylı taslak `409 PHYSICAL_MOTION_BLOCKED` alır ve rovera hiçbir komut gitmez; Dur ≤ 3 s'de rovera ulaşır; olay kaydında Türkçe neden yazar.
3. `GS_PHYSICAL_MOTION=allowed` ile aynı uçta hedef komutu TLS üzerinden rovera ulaşır ve ≤ 10 s'de yanıt gelir.
4. Yanlış şifre ve yanlış CA'da backend bağlanmaz, komut gitmez; ön kontrol nedeni açıkça söyler ("Not authorized", sertifika hatası).
5. Adresi boş fiziksel uç dosyasında backend açılmaz ve nedenini yazar (adres tahmin edilmez).
6. Ekranın aldığı veri yapısı (`/api/rover`, `/api/health`, `/api/gateway` alan adları) iki Gateway'de aynıdır.

## Ortam

- Experiment ID: EXP_GCS_007
- Tarih/saat: 2026-12-03 00:09 (yerel)
- Araştırmacı: Zeynep Çakır (araç ve betik), insan sahibi Zeynep Çakır (Mac'te koşturdu)
- Git commit / branch: `develop` `6181da9` üstüne `feature/gs-gateway-endpoint` (commit öncesi)
- Host: macOS 27.0.1, arm64, Python 3.10.22; broker, Fake Rover, backend ve ölçüm aynı bilgisayarda
- Broker: mosquitto version 2.1.2 (deney klasöründe geçici yapılandırma, rastgele boş portlar); sertifikalar OpenSSL 4.1.0 23 Oct 2026 (Library: OpenSSL 4.1.0 23 Oct 2026) ile üretildi, 2 gün geçerli, deney sonunda silindi
- Rover: Fake Rover (`rover-mock --home 0,0`, `runtime_mode fake`); backend `GS_EVENT_LOG=off`, `VIDEO_TRANSPORT=TBD`
- Testler: backend 190 passed; frontend 97 passed + build (A'da geçti).

## Yöntem

Tek komut: `uv run --project ground_station/backend python ground_station/tools/gateway_check.py rehearsal --out results.jsonl`, sonra `report`. Uç dosyaları (`ground_station/gateways/*-rehearsal.env`, `physical-wrongpw.env`, `physical-wrongca.env`, `physical-empty.env`) git dışıdır ve deney sonunda silinir. Ham sonuç: `raw/EXP_GCS_007_results.jsonl`.

## Sonuç

| Aşama | No | Kontrol | Sonuç | Ayrıntı |
|---|---|---|---|---|
| R1 fake (düz) | R1.1 | Backend açıldı (GS_GATEWAY=fake-rehearsal) | GEÇTİ |  |
| R1 fake (düz) | R1.2 | Broker'a bağlandı | GEÇTİ | 0.0 sn |
| R1 fake (düz) | R1.3 | Rover ekranda (telemetry/status) | GEÇTİ | 0.0 sn |
| R1 fake (düz) | R1.4 | /api/gateway doğru | GEÇTİ | fake-rehearsal 127.0.0.1:58926 |
| R1 fake (düz) | R1.5 | Hedef komutu rovera ulaştı ve yanıt geldi | GEÇTİ | HTTP 202, rover durumu running |
| R2 fiziksel prova (TLS+şifre) | R2.1 | Backend açıldı (GS_GATEWAY=physical-rehearsal) | GEÇTİ |  |
| R2 fiziksel prova (TLS+şifre) | R2.2 | TLS + şifre ile broker'a bağlandı | GEÇTİ | 0.0 sn |
| R2 fiziksel prova (TLS+şifre) | R2.3 | Aynı rover ekranda | GEÇTİ | 0.0 sn |
| R2 fiziksel prova (TLS+şifre) | R2.4 | /api/gateway: fiziksel, TLS, şifre, kilit | GEÇTİ | physical-rehearsal, TLS True, kilit blocked, uyarı: Gateway adı 'physical-rehearsal' ama rover runtime_mode 'fake' bildiriyor |
| R2 fiziksel prova (TLS+şifre) | R2.5 | Hareket komutları kilitli (409), rovera hiçbir şey gitmedi | GEÇTİ | [(409, 'PHYSICAL_MOTION_BLOCKED'), (409, 'PHYSICAL_MOTION_BLOCKED'), (409, 'PHYSICAL_MOTION_BLOCKED')], rovera giden 0 |
| R2 fiziksel prova (TLS+şifre) | R2.6 | Onaylanan taslak da kilitli | GEÇTİ | taslak 201/ready, onay 409 PHYSICAL_MOTION_BLOCKED |
| R2 fiziksel prova (TLS+şifre) | R2.7 | Dur komutu kilitli değil, rovera ulaştı | GEÇTİ | HTTP 202 |
| R2 fiziksel prova (TLS+şifre) | R2.8 | Olay kaydında Türkçe kilit nedeni | GEÇTİ | Fiziksel hareket kilitli: Gateway 'physical-rehearsal' fiziksel bir rover. Elektrik/araç g |
| R3 fiziksel, hareket izni açık | R3.1 | Backend açıldı (GS_PHYSICAL_MOTION=allowed) | GEÇTİ |  |
| R3 fiziksel, hareket izni açık | R3.2 | /api/gateway: kilit açık | GEÇTİ | allowed |
| R3 fiziksel, hareket izni açık | R3.3 | Hedef komutu TLS üzerinden rovera ulaştı, yanıt geldi | GEÇTİ | HTTP 202, rover durumu running |
| R4 yanlış şifre | R4.1 | Backend açıldı (yanlış şifre) | GEÇTİ |  |
| R4 yanlış şifre | R4.2 | Bağlanmadı, komut gönderilmedi | GEÇTİ | broker_connected False, komut HTTP 409 |
| R4 yanlış şifre | R4.3 | Ön kontrol nedeni açıkça söylüyor | GEÇTİ | Not authorized |
| R5 yanlış sertifika | R5.1 | Backend açıldı (yanlış sertifika (başka ca)) | GEÇTİ |  |
| R5 yanlış sertifika | R5.2 | Bağlanmadı, komut gönderilmedi | GEÇTİ | broker_connected False, komut HTTP 409 |
| R5 yanlış sertifika | R5.3 | Ön kontrol nedeni açıkça söylüyor | GEÇTİ | TLS/sertifika hatası: CERTIFICATE_VERIFY_FAILED |
| R6 adres boş | R6.1 | Adres boşken backend açılmadı, nedeni yazdı | GEÇTİ | çıkış kodu 1; ground_station/gateways/physical-empty.env içinde MQTT_HOST boş: bu Gateway'in adresi henüz belli değil (TBD). |
| R7 arayüz sözleşmesi | R7.1 | Ekranın aldığı veri yapısı iki Gateway'de aynı | GEÇTİ | /api/rover, /api/health ve /api/gateway alanları aynı |

Toplam: 24/24 geçti

Genel: PASSED, 24/24 kontrol geçti (fake 5/5, fiziksel prova TLS+şifre 8/8, kilit açık 3/3, yanlış şifre 3/3, yanlış sertifika 3/3, adres boş 1/1, UI contract aynı 1/1).

## Yorum ve sınırlar

- Gateway değişimi yalnız ayar: aynı backend ve ekran, düz ve TLS + şifreli broker'da aynı alanları verdi. Fiziksel uçtaki uyuşmazlık uyarısı ("rover runtime_mode fake") bilerek görüldü: provada rover Fake Rover'dır.
- Tek bilgisayar: gerçek özel ağ/Tailscale gecikmesi, sertifika dağıtımı ve fiziksel `rover_gateway` W11'de denenecek. Bu deney bir güvenlik iddiası değildir; Ground Station kilidi rover tarafındaki güvenlik kapılarının yerine geçmez.
