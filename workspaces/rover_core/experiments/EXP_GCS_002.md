# EXP_GCS_002 — Ground Station backend'den git ve eve dön (Gazebo Gateway)

## Deney Başlığı

EXP_GCS_001 düzeneğinin devamı (aynı launch testi, aynı oturum, tarama ve durdurmadan sonra). Zeynep'in değişmemiş backend'inin kalan iki komut yolu: `POST /api/missions/navigate` (yerel harita hedefi) ve `POST /api/missions/return_home`. Ayrıca backend'in kendi reddettiği iki istek: WGS84 hedefi (GNSS/RTK ve georeference politikası kabul edilene kadar kapalı) ve 2 köşeli alan (şema en az 3 köşe ister).

## Hipotez

Eşikler `rover_bringup/test/test_sim_ground_station_backend.py` `test_3`/`test_4`'te koşudan önce sabitlendi (2026-11-24).

1. WGS84 `navigate` → 409; 2 köşeli `survey` → 422. Rover'a hiçbir şey gitmez.
2. `navigate` (2.0, −1.5), yaw 0:
   - 202 döner, görev ≤ 300 s içinde `completed`, `failed` yok;
   - gerçek konum hedefe ≤ 0.45 m (Nav2 `xy_goal_tolerance` 0.3 m + harita/dünya çerçeve farkı, EXP_SURVEY_006 analizi);
   - sürerken operasyon durumu `autonomous` görülür, bitişten 10 s sonra `autonomous` değil;
   - görevin olay kaydı var; reddedilen `invalid_json` / `schema_invalid` / `rover_id_mismatch` 0.
3. `return_home` (Gateway `home_xy` 0,0): madde 2 ile aynı ölçütler, hedef (0, 0).
4. Kapanış denetimi. 3 tekrar.

## Ortam

Gazebo + Gateway + broker + Ground Station backend (EXP_GCS_001 ile aynı)

- Experiment ID: EXP_GCS_002
- Tarih/saat: 2026-11-24
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas; backend sahibi Zeynep Çakır (kodu değiştirilmedi)
- Git commit / branch: `feature/r12-lidar-loss` (`origin/develop` `dfd751a` üstüne)
- Container image / config: EXP_GCS_001 ile aynı
- MQTT sözleşmesi 1.1.0, payload 1.0.0 (değişmedi)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (3/3, 2026-11-24, `feature/r12-lidar-loss`; eşikler değişmedi; backend kodu değişmedi).

| Koşu | WGS84 / 2 köşe | `navigate` süre, varış hatası | `return_home` süre, varış hatası | Reddedilen |
|---|---|---|---|---|
| n1 | 409 `WGS84_DISABLED` / 422 | 83 s, 0.26 m | 45 s, 0.24 m | 0 |
| n2 | 409 / 422 | 84 s, 0.25 m | 45 s, 0.25 m | 0 |
| n3 | 409 / 422 | 34 s, 0.25 m | 45 s, 0.26 m | 0 |

- Her görevde backend'de `running` → `completed`; olay kaydı "Komut gönderildi: Hedefe git (2.0, -1.5)" / "Eve dön" → "kabul edildi" → "sürüyor" → "tamamlandı". Bitişten 10 s sonra operasyon durumu `idle`.
- Varış hatası her koşuda 0.24–0.26 m: Nav2 hedefi `xy_goal_tolerance` (0.3 m) sınırına gelince bitiriyor. Gereken doğruluk bundan küçükse navigate için ayrı bir hassas hedef ayarı gerekir (sahip kararı).
- `navigate` süresi n3'te 34 s, n1–n2'de 83–84 s. Olası neden, EXP_GCS_001 durdurmasından sonra aracın kaldığı yer ve yönün koşudan koşuya farklı olması; ölçülmedi. Eşik dışı bir gözlemdir.
- Gözlem: yoklamalarda görev biterken bir an `manual` da görüldü. Gateway eşlemesi (ADR 2026-11-11) gereği görev bitince Nav2'nin son sıfır komutları kısa süre "elle sürüş" olarak görünüyor, sonra `idle`. Arayüzde bir anlık "elle sürüş" yazısı olarak görülebilir.
- Aynı koşularda EXP_GCS_001 de yeniden geçti (n1–n3: anomali 0.13–0.16 m, durdurma 0.1 s / 1.5–1.7 s); EXP_GCS_001 toplam 6/6.
- Simülasyondur; güvenlik veya temizlik iddiası değildir.
