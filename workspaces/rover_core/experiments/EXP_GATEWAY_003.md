# EXP_GATEWAY_003 — R12: tarama sırasında MQTT üzerinden operatör "Durdur" komutu

## Deney Başlığı

MVP R12 hata senaryosu "cancellation". Ground Station yerine geçen MQTT istemcisi, EXP_SURVEY_001 poligonunda (4 × 3 m, engelsiz) `command/survey_area` gönderir. Ulaşılabilir alanın en az %25'i taranmışken ve araç sürerken `command/stop` gönderir. Ölçülenler:

- araç durup durmadığı ve durduktan sonra kıpırdamadan kaldığı;
- görev ve taramanın `cancelled` bitip bitmediği ve kısmi alanın dürüstçe raporlanıp raporlanmadığı;
- durdurmadan sonra yeni tarama verisi gelip gelmediği;
- harita arşivinin iptal sonucunu kaydedip kaydetmediği.

Revizyon (koşudan önce, kod incelemesi): Gateway, durdurulan görevin `mission/survey_status`'unu son `running` hâlinde bırakıyordu. Görev etkin olmadığı için tarama sonucu yok sayılıyordu. R12 tazeleme kuralıyla bu yanlış durum bir de taze tutulacaktı. Düzeltme: durdurma ve görev değişiminde tarama durumu hemen `cancelled` olarak gönderilir; tarama düğümünün son alanları gelince yeniden gönderilir.

## Hipotez

Eşikler `rover_bringup/test/test_sim_gateway_stop.py`'de koşudan önce sabitlendi (2026-11-23):

1. Her mesaj şemaya uyar (geçersiz 0).
2. Durdurmadan sonra `mission/status` ≤ 10 s içinde `cancelled`. `accepted` bir kez geldi, `completed` hiç gelmedi, son durum `cancelled`.
3. Durdurma anında araç gerçekten sürüyor (> 0.10 m/s sim). Durdurmadan sonra ≤ 15 s duvar içinde 0.05 m/s altına iner ve sonraki 30 s duvarda en çok 0.10 m kayar.
4. `mission/survey_status` son fazı `cancelled`, ilerleme < %100, geçerli taranan < ulaşılabilir alan. Ayrıntıda "safe / clear / cleared / mine-free" yok.
5. Görevin harita arşivi oluşur; sonucu `cancelled`, eksik katman yok.
6. İptalden 3 s sonra yeni rota revizyonu ve anomali gelmez (yenileme yalnız son rotayı tekrarlar). Durdurmadan 10 s sonra `telemetry/status`'ta `autonomous` görülmez.
7. Kapanış denetimi. 3 tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_GATEWAY_003
- Tarih/saat: 2026-11-23
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r12-gateway-reconnect`
- Container image / config: `ika-r8` (`ika-dev-sim`, ağ `none`); broker `eclipse-mosquitto:2.0.18`, yalnız sim konteynerinin ağ alanında, kimlik doğrulamasız
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition
- MQTT sözleşmesi 1.1.0, payload 1.0.0 (değişmedi)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (3/3, 2026-11-23, `feature/r12-gateway-reconnect`; eşikler değişmedi).

| Koşu | Durdurmada hız | `cancelled` | Durma (< 0.05 m/s) | 30 s kayma | İlerleme | Geçerli / ulaşılabilir | Arşiv sonucu |
|---|---|---|---|---|---|---|---|
| r12s1 | 0.42 m/s | 0.1 s | 2.9 s | 0.000 m | %27.3 | 3.28 / 12.0 m² | `cancelled` / `CANCELLED` |
| r12s2 | 0.42 m/s | 0.1 s | 2.8 s | 0.000 m | %26.3 | 3.16 / 12.0 m² | `cancelled` / `CANCELLED` |
| r12s3 | 0.42 m/s | 0.0 s | 2.6 s | 0.000 m | %26.3 | 3.16 / 12.0 m² | `cancelled` / `CANCELLED` |

- Taranmamış alan `unknown` (8.72–8.84 m²) olarak raporlandı; "taranmamış" zemin hiçbir yerde başka bir anlamla adlandırılmadı. Son tarama ayrıntısı `Survey cancelled`; bu, tarama düğümünün son durumudur ve Gateway'in geçici `cancelled` iletisinin yerini aldı.
- Durdurmadan 10 s sonra `autonomous` görülmedi. İptalden sonra yeni rota revizyonu ya da anomali gelmedi. Geçersiz mesaj 0; kapanış temiz.


- Simülasyondur. Yazılım durdurması fiziksel acil durdurmanın yerine geçmez; fiziksel E-stop ROS'tan bağımsızdır (ROVER_COMMUNICATION_INTERFACE_V1). Güvenlik veya temizlik iddiası değildir.
