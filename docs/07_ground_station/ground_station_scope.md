# Ground Station Scope

Current core also includes local-map survey polygon assignment; 3D/elevation, traversability, survey-state, suspected-hazard and candidate-route layers; detector/mission health; and auditable exports. `scanned_no_indication` is never labeled safe/cleared. See [GROUND_SURVEY_UI.md](GROUND_SURVEY_UI.md) and the canonical Gateway contract.

Ground Station, operatörün rover'ı izlemesini, görev vermesini ve sistem çıktısını anlamasını sağlayan uygulamadır.

## Fonksiyonlar

- Harita.
- Hedef/waypoint seçme.
- Görev gönderme.
- Canlı kamera.
- Telemetri.
- Sistem durumu.
- AI tespitleri.
- Loglar.
- Görev geçmişi.

## Kullanıcı Akışı

1. Operatör haritadan hedef veya alan seçer.
2. UI backend'e görev isteği gönderir.
3. Backend mission JSON üretir.
4. Backend MQTT üzerinden rover'a komut yollar.
5. Rover görev durumunu ve telemetriyi döner.
6. UI WebSocket ile canlı güncellenir.

