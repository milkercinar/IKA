# EXP_GCS_001 — Ground Station backend'i Gazebo Gateway'e karşı (tarayıcısız uçtan uca)

## Deney Başlığı

[simulation_test_plan.md](../../../docs/11_testing/simulation_test_plan.md) başarı ölçütü: `UI -> backend -> MQTT -> gateway -> ROS2/Gazebo -> telemetry/event -> UI`. Bugüne kadarki Gateway deneyleri (EXP_GATEWAY_001/002/003) Ground Station yerine düz bir MQTT istemcisi kullandı. Bu deney Zeynep'in değişmemiş FastAPI backend'ini (`ground_station/backend`, depo kaynağından) aynı Gazebo + Gateway + broker düzeneğine bağlar. Test yalnız backend'in HTTP yollarını kullanır, yani arayüzün yaptığını yapar: tarama gönder, `/api/rover`, `/api/missions` ve `/api/events`'i yokla, durdur. Tarayıcı ve React arayüzü kapsam dışıdır; [SIM_V0_1_RELEASE_CHECKLIST.md](../../../docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md) 5. adımdaki elle gösterimin yerini tutmaz.

Ortam notu: sim imajının ağı yok, backend bağımlılıkları (fastapi, uvicorn, paho-mqtt 2.1, jsonschema 4.26, …) imajda yok. Makinedeki `uv sync --locked` ortamının site-packages'ı konteynerde geçici bir dizine kopyalandı ve `GS_BACKEND_SITE` ile verildi; imaj değişmedi. Backend'in kendi testleri bu ortamla konteynerde 42 geçti, 2 atlandı (mosquitto ikilisi yok).

## Hipotez

Eşikler `rover_bringup/test/test_sim_ground_station_backend.py`'de koşudan önce sabitlendi (2026-11-24).

Tarama (EXP_HAZARD_001 poligonu, `inert_01` çevresi):

1. `POST /api/missions/survey` 202 döner; görev ≤ 120 s içinde `/api/missions`'ta `running` olur.
2. Görev `completed` biter, `failed` hiç görülmez.
3. Backend'deki son tarama durumu `completed`, ya da yalnız madde 7 gerekçesiyle `partial`.
4. Backend'de görev için `perception/ground_anomalies` var. Hepsi `suspected_hazard`, en yakını hedefe ≤ 0.35 m. Olay kaydında görevin `mission_state`, `survey_phase` ve `survey_hazard` olayları var.
5. Reddedilen gelen mesaj: `invalid_json`, `schema_invalid`, `rover_id_mismatch` 0.
6. Görev sürerken her yoklamada:
   - broker bağlı;
   - `telemetry_status` eskimemiş;
   - en yeni yerel poz ≤ 3.0 s yaşında;
   - olay kaydında `rover_silent` yok.
7. Olay metinlerinde ve tarama ayrıntısında "safe / clear / cleared / mine-free / güvenli / temiz / mayınsız" geçmez. Backend'in kendi "güvenli demek değil" olumsuzlaması bunun dışındadır.

Durdurma (EXP_SURVEY_001 poligonu, araç hareket ederken):

8. `POST /api/missions/{id}/stop` 202 döner; görev ≤ 15 s içinde `cancelled`.
9. Gerçek hız ≤ 15 s içinde < 0.05 m/s; sonraki 10 s'de kayma ≤ 0.05 m.
10. Tarama durumu `cancelled`; operasyon durumu `autonomous` değil; görevin `warn` seviyeli durum olayı var.
11. Kapanış denetimi. 3 tekrar.

## Ortam

Gazebo + Gateway + broker + Ground Station backend

- Experiment ID: EXP_GCS_001
- Tarih/saat: 2026-11-24
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas; backend sahibi Zeynep Çakır (kodu değiştirilmedi)
- Git commit / branch: `feature/r12-lidar-loss` (`origin/develop` `ab52b1a` üstüne)
- Container image / config: `ika-r8` (`ika-dev-sim`); broker `eclipse-mosquitto:2.0.18`, `--network container:ika-r8`, kimlik doğrulamasız; backend `GS_EVENT_LOG=off`, `127.0.0.1` rastgele port
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition
- MQTT sözleşmesi 1.1.0, payload 1.0.0 (değişmedi)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (3/3, 2026-11-24, `feature/r12-lidar-loss`; eşikler değişmedi; backend kodu değişmedi).

| Koşu | Tarama süresi | Görev durumları (backend) | Tarama sonu | Anomali hatası | En büyük poz yaşı | Reddedilen | Durdurma: `cancelled` / durma / 10 s kayma |
|---|---|---|---|---|---|---|---|
| g1 | 625 s | `running` → `completed` | `partial` madde 7 (0.12 m²) | 0.12 m | 0.50 s | 0 | 0.1 s / 1.8 s / 0.000 m |
| g2 | 634 s | `running` → `completed` | `partial` madde 7 (0.12 m²) | 0.15 m | 0.50 s | 0 | 0.1 s / 1.7 s / 0.000 m |
| g3 | 621 s | `running` → `completed` | `partial` madde 7 (0.08 m²) | 0.12 m | 0.50 s | 0 | 0.1 s / 1.6 s / 0.000 m |

- Reddedilen gelen mesaj her türde 0 (`invalid_json`, `schema_invalid`, `rover_id_mismatch`, `duplicate`, `stale_retained`). Broker kopması 0, `telemetry_status` eskimesi 0, `rover_silent` 0.
- Operatör olay kaydı (Türkçe, backend'in kendi metni): "Komut gönderildi: Alanı tara, 4 köşe" → "kabul edildi" → "sürüyor" → "Tarama: taranıyor" → "şüpheli nokta sayısı 1 (güvenli demek değil, aday)" → "rota yeniden planlanıyor" → "kısmen bitti, %100" → "Görev: tamamlandı". Durdurmada "sürüyor → iptal edildi (Stopped: operator_request)" (`warn`); operasyon durumu `idle`.
- Gözlem (Ground Station için): madde 7 bitişinde görev `completed`, tarama `partial` ve ilerleme %100. Olay kaydı bunu "kısmen bitti, %100" diye gösteriyor; Oğuzhan'ın K2'deki "`completed` + `phase: partial`" teyidiyle uyumlu.
- Ek tekrar (n1–n3, EXP_GCS_002 ile aynı oturumlar, aynı eşikler): 3/3 PASSED; tarama 625–640 s, anomali 0.13–0.16 m, reddedilen 0, durdurma 0.1 s / 1.5–1.7 s, kayma ≤ 0.001 m. Toplam 6/6.
- g3'te `created` durumu da görüldü (Gateway bazen `created`'ı ayrı gönderiyor); eşikleri etkilemez.
- Simülasyondur. Gerçek ağ, kimlikli/TLS broker ve tarayıcı arayüzü kapsam dışıdır. Dedektör başarımı, güvenlik veya temizlik iddiası değildir.
