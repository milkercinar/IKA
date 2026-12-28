| Aşama | No | Kontrol | Sonuç | Ayrıntı |
|---|---|---|---|---|
| Uçtan uca demo | D1 | Backend açık, broker bağlı | GEÇTİ | rover_id ika-dev-oguzhan, sözleşme 1.2.0 |
| Uçtan uca demo | D2 | Rover verisi ekranda (taze durum mesajı) | GEÇTİ | 0.0 s, mod gazebo |
| Uçtan uca demo | D3 | Noktaya git (2, 1) tamamlandı ve rover hedefte | GEÇTİ | HTTP 202, durum completed, 7.6 s, konum (1.828, 0.825) |
| Uçtan uca demo | D4 | Alan taraması kabul edildi (24 m²) | GEÇTİ | HTTP 202 |
| Uçtan uca demo | D5 | Tarama rotası ve şüpheli nokta ekranda | KALDI | şüpheli nokta 0 (300. s), rota var |
| Uçtan uca demo | D6 | Tarama son durumu geldi (completed/partial) | GEÇTİ | completed, %100, şüpheli bölge 1, 0 s |
| Uçtan uca demo | D7 | Tespit mesajları geliyor (kamera kutuları) | KALDI | perception_detections hiç gelmedi |
| Uçtan uca demo | D8 | Yazılı/sesli istek -> taslak -> onay -> görev tamamlandı | GEÇTİ | taslak Yerel haritada x=1 m, y=2 m noktasına git., onay HTTP 202, durum completed |
| Uçtan uca demo | D9 | Durdur: giden görev iptal oldu | GEÇTİ | durdur -> cancelled 57 ms (sınır 2000) |
| Uçtan uca demo | D10 | Eve dön tamamlandı, rover evde | GEÇTİ | durum completed, 13.1 s, konum (0.202, 0.179) |
| Uçtan uca demo | D11 | Olay kaydı demo adımlarını yazdı | KALDI | eksik: ['hazard_new'] |
| Uçtan uca demo | D12 | MQTT'de video yok: yalnız sözleşme konuları, küçük mesajlar (3B harita ayrı sınırla) | GEÇTİ | 11 konu, en büyük mesaj 1022 B (sınır 65536), 3B harita en büyük 320435 B (sınır 409600), sözleşme dışı: yok |
| Uçtan uca demo | D13 | Canlı 3B harita panele geliyor, anlık durum ve olay akışına girmiyor | GEÇTİ | 40000 nokta, yaş 4.8 s, kırpıldı: True, anlık durumda: False |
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
| Kullanıcı hataları | E12 | Rover'ın reddi (3000 m² alan) ekranda nedeniyle görünüyor | GEÇTİ | durum failed, kod SURVEY_REJECTED, olay: Görev d85c2fdf: başarısız (Tarama alanı araç tarafından reddedildi, kod SURVEY_R |

Toplam: 22/25 geçti
