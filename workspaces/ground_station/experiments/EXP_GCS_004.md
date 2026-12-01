# EXP_GCS_004 — Fake Rover eşitlik düzeltmesinden sonra EXP_GCS_003'ün Fake tarafı yeniden

## Deney Başlığı

EXP_GCS_003 Bulgu 1'in (Fake Rover taranmamış zemin kalmışken `completed` / `ALL_REACHABLE_CELLS_VISITED` diyordu; aynı poligonda ikinci tarama 0.5 s'de bitiyor, durdurma hiç çalışamıyordu) düzeltmesi `GS-PARITY-LATENCY-001` ile yapıldı. Aynı sürücü (`scripts/gcs_backend_drive.py`, Oğuzhan'ın, değiştirilmedi) ve aynı ölçütlerle Fake tarafı yeniden koşuldu.

## Hipotez

`scripts/gcs_backend_drive.py` içindeki ölçütler (2026-11-24'te sabitlendi, değişmedi): 409/422 ret kodları; tarama `completed`, tarama sonu `completed` ya da `partial`, olay türleri; 1 s sonra durdurulan tarama ≤ 15 s içinde `cancelled` ve tarama sonu `cancelled`; git ve eve dön `completed`; reddedilen `invalid_json`/`schema_invalid`/`rover_id_mismatch` 0; olay kaydında yasak sözcük yok. Ek olarak (Fake Rover birim testleri): `ALL_REACHABLE_CELLS_VISITED` ise bilinmeyen ulaşılabilir alan ≤ %2.

Fake Rover: `--scenario repeated_anomaly --seed 42 --time-scale 1 --home 0,0`. Sürücü: `--stop-after 1`, poligon `(1,0) (4.5,0) (4.5,2.8) (1,2.8)` (EXP_GCS_003 ile aynı). 3 tekrar.

## Ortam

- Experiment ID: EXP_GCS_004
- Tarih/saat: 2026-12-01 21:19 (yerel)
- Araştırmacı: Zeynep Çakır (betik ve kod), insan sahibi Zeynep Çakır (Mac'te koşturdu)
- Git commit / branch: `develop` `d743f8b` üstüne `feature/gs-parity-latency` (commit öncesi, yalnız bu görevin değişiklikleri)
- Host: macOS 27.0.1, arm64, Python 3.10.22
- Broker: mosquitto version 2.1.2, ayrı port 1884, varsayılan ayar (kimliksiz, yalnız localhost); backend 127.0.0.1:8010, `GS_EVENT_LOG=off`
- MQTT sözleşmesi 1.1.0, payload 1.0.0

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: Fake (L0)

## Sonuç

PASSED: 3/3.

| Koşu | 409/422 | Tarama | Durdurulan tarama | Git / eve dön | Reddedilen | Başarısız ölçüt |
|---|---|---|---|---|---|---|
| f1 | 409/422 | `completed` / `completed` `ALL_REACHABLE_CELLS_VISITED`, 52.2 s, belirti 1 | 0.5 s'de `cancelled`, tarama `cancelled` | `completed` / `completed` | 0 | — |
| f2 | 409/422 | `completed` / `completed` `ALL_REACHABLE_CELLS_VISITED`, 52.6 s, belirti 1 | 0.5 s'de `cancelled`, tarama `cancelled` | `completed` / `completed` | 0 | — |
| f3 | 409/422 | `completed` / `completed` `ALL_REACHABLE_CELLS_VISITED`, 52.5 s, belirti 1 | 0.5 s'de `cancelled`, tarama `cancelled` | `completed` / `completed` | 0 | — |

- Düzeltme öncesi (EXP_GCS_003 f1–f3): durdurulan tarama 0.5 s'de `completed` (durdurma gönderilemedi), ölçüt 3 başarısız.
- Düzeltme: tamamlama kuralı Gazebo'nun `rover_survey` `coverage.completion`'ı ile aynı; keep-out içindeki rota noktaları kenara taşınıyor, araç içerideyse önce çıkıyor; şeritler üst kenara kadar yayılıyor. Kod `PARTIAL_UNSCANNED_OR_UNREACHABLE` (Gazebo ile aynı).
- Ham çıktı: `workspaces/ground_station/experiments/raw/EXP_GCS_004_f*.json`.
- Sağlayıcı eşitliği yalnız dış sözleşme davranışıdır; Fake Rover tarama ve belirti değerleri sentetiktir, güvenlik ya da temizlik iddiası değildir.
- Sonraki adım: Gazebo tarafı EXP_GCS_003 z4–z6'da zaten geçti; Oğuzhan Bulgu 1 handoff'unu kapatır.
