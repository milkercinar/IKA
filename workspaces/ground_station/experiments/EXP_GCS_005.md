# EXP_GCS_005 — Ground Station eşitlik, süreklilik ve gecikme (Fake Rover, tek bilgisayar)

## Deney Başlığı

W09: Ekrana giden veri roverın gönderdiğiyle aynı mı (eşitlik), kesintisiz mi (süreklilik), ne kadar gecikmeli (gecikme)? `ground_station/tools/gcs_latency.py` aynı rover'ı aynı anda broker'dan ve backend'in `/ws` WebSocket'inden dinler. Tarayıcının çizim süresi ölçülmedi (ekran `/ws`'den sonrası).

## Hipotez

Eşikler koşudan önce aracın içinde sabitlendi (2026-12-01; geçici, ekip hedefi değil):

1. Eşitlik: broker'da görülen her rover mesajı WebSocket'e aynı `message_id` ve aynı JSON ile gelir; fazladan mesaj yok (backend'in reddettikleri ayrıca sayılır).
2. Süreklilik: hiçbir konuda iki mesaj arası `stale_after_seconds`'ı aşmaz.
3. Gecikme (p95): rover zaman damgası -> WebSocket ≤ 250.0 ms; backend payı (broker -> WebSocket) ≤ 100.0 ms.
4. Komut: 20 git + durdur çifti; hepsi yanıtlanır ve `cancelled` biter; HTTP -> ilk `mission_status` p95 ≤ 500.0 ms; durdur -> `cancelled` p95 ≤ 1000.0 ms.

Yük: dinleme sırasında 96 m² tarama (`0,0 12,0 12,8 0,8`, `repeated_anomaly`, seed 42), 40 s; sonra tarama durdurulup 20 komut çifti. İki koşu: A varsayılan broker, B `set_tcp_nodelay true` (`ground_station/tools/mosquitto_dev.conf`). Backend ve Fake Rover iki koşuda da `TCP_NODELAY` kullanıyor (bu görevde eklendi).

## Ortam

- Experiment ID: EXP_GCS_005
- Tarih/saat: 2026-12-01 21:19 (yerel)
- Araştırmacı: Zeynep Çakır (araç ve betik), insan sahibi Zeynep Çakır (Mac'te koşturdu)
- Git commit / branch: `develop` `d743f8b` üstüne `feature/gs-parity-latency` (commit öncesi)
- Host: macOS 27.0.1, arm64, Python 3.10.22; rover, broker, backend ve ölçüm aynı bilgisayarda (aynı saat)
- Broker: mosquitto version 2.1.2, port 1884; backend 127.0.0.1:8010, `GS_EVENT_LOG=off`
- MQTT sözleşmesi 1.1.0, payload 1.0.0

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: Fake (L0)

## Sonuç

| Koşu | Sonuç | Mesaj / kayıp / değişen / fazla | Rover -> WS ms p50 / p95 / max | Backend payı ms p50 / p95 | Komut yanıtı | Komut -> yanıt ms p50 / p95 | Durdur -> cancelled ms p50 / p95 |
|---|---|---|---|---|---|---|---|
| A varsayılan broker | PASSED | 336 / 0 / 0 / 0 | 4.0 / 10.1 / 14.3 | 1.8 / 5.6 | 20/20 | 9.4 / 22.2 | 6.6 / 10.0 |
| B nodelay broker | PASSED | 337 / 0 / 0 / 0 | 4.1 / 9.6 / 14.0 | 2.0 / 4.8 | 20/20 | 11.4 / 18.2 | 8.5 / 11.2 |

Konu bazında (koşu B):

| Konu | Mesaj | Rover -> WS ms p50 / p95 | Hız Hz | En büyük boşluk s | stale_after s | Aşan boşluk |
|---|---|---|---|---|---|---|
| `mission_status` | 84 | 4.2 / 9.7 | 1.33 | 2.09 | 30.0 | 0 |
| `mission_survey_status` | 24 | 5.4 / 12.5 | 0.38 | 2.09 | 30.0 | 0 |
| `navigation_survey_route` | 5 | 4.4 / 11.9 | 0.08 | 10.09 | 30.0 | 0 |
| `perception_detections` | 17 | 3.6 / 6.9 | 0.27 | 9.83 | — | 0 |
| `perception_ground_anomalies` | 12 | 4.9 / 8.7 | 0.19 | 18.04 | — | 0 |
| `telemetry_battery` | 6 | 3.4 / 4.9 | 0.09 | 10.07 | 60.0 | 0 |
| `telemetry_pose` | 118 | 3.9 / 8.1 | 1.93 | 0.54 | — | 0 |
| `telemetry_status` | 71 | 4.2 / 8.9 | 1.14 | 2.09 | 10.0 | 0 |

Konu bazında (koşu A):

| Konu | Mesaj | Rover -> WS ms p50 / p95 | Hız Hz | En büyük boşluk s | stale_after s | Aşan boşluk |
|---|---|---|---|---|---|---|
| `mission_status` | 84 | 3.9 / 11.8 | 1.33 | 2.09 | 30.0 | 0 |
| `mission_survey_status` | 24 | 5.7 / 9.8 | 0.38 | 2.1 | 30.0 | 0 |
| `navigation_survey_route` | 5 | 7.6 / 11.2 | 0.08 | 10.07 | 30.0 | 0 |
| `perception_detections` | 15 | 3.7 / 5.7 | 0.24 | 14.2 | — | 0 |
| `perception_ground_anomalies` | 13 | 4.3 / 6.6 | 0.21 | 16.93 | — | 0 |
| `telemetry_battery` | 6 | 3.3 / 4.0 | 0.1 | 10.09 | 60.0 | 0 |
| `telemetry_pose` | 118 | 3.9 / 7.5 | 1.93 | 0.53 | — | 0 |
| `telemetry_status` | 71 | 3.8 / 9.6 | 1.14 | 2.09 | 10.0 | 0 |

Uyarılar / başarısız ölçütler: A yok; B yok.

Bulgu (bulutta geliştirilirken görüldü, Mac'te yukarıdaki koşularla ölçüldü): varsayılan mosquitto ile QoS 1 saklanan konular (durum, görev) arka arkaya gelince ~40 ms bekliyordu (Nagle + gecikmeli ACK). Bulutta: istemcilerde ve broker'da nodelay yokken rover -> WS p95 46 ms, durdur -> cancelled p95 89 ms; yalnız istemcilerde 46 / 49 ms; ikisinde birden 5 / 6 ms.

- Ham çıktı: `workspaces/ground_station/experiments/raw/EXP_GCS_005_*.json`.
- Tek bilgisayar ölçümüdür; Tailscale/saha ağı ve fiziksel rover dahil değildir. Gazebo (TURAN) ile tekrar: rover saati farklı olacağı için yalnız backend payı ve komut gidiş-dönüşü geçerli (araç uyarır).
- Sonraki adım: TURAN uyanınca Gazebo Gateway'e karşı aynı araç (`--label gazebo`); TURAN broker'ına `set_tcp_nodelay true` Oğuzhan'ın kararı.
