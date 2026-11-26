# EXP_GATEWAY_001 — R9: MQTT üzerinden uçtan uca alan taraması (Gazebo + Gateway + broker)

## Deney Başlığı

MVP R9: Ground Station yerine geçen bir MQTT istemcisi `command/survey_area` gönderir. `rover_gateway` bunu `SurveyArea` hedefine çevirir. Tarama EXP_HAZARD_001 poligonunda (inert_01 çevresi) koşar: anomali, bölge, keep-out ve yeniden planlama dahil. Test, broker'a ulaşan her mesajı ortak sözleşmeyle (`compatibility/mqtt_contract.yaml`, `interfaces/schemas/`) denetler.

## Hipotez

Eşikler `rover_bringup/test/test_sim_gateway_survey.py`'de koşudan önce sabitlendi (2026-11-23):

1. Bütün rover konularındaki her mesaj şemaya uyar (geçersiz 0).
2. Görev durumu: `accepted` tam bir kez (aynı `message_id` ikinci kez gönderilir, çalışmaz), sonra `running`, son durum `completed`. Madde 7 `partial` tarama da görevi bitirmiş sayılır.
3. `mission/survey_status` son fazı `completed`, ya da yalnız madde 7 gerekçesiyle `partial`. Ayrıntıda "safe / clear / cleared / mine-free" yok.
4. `perception/ground_anomalies`: en az bir mesaj, görevin kimliğiyle; hepsi `suspected_hazard`, güven < 1, gözlem ≥ 1. En yakın anomali hedefe ≤ 0.35 m (EXP_HAZARD_001 ile aynı). İlk mesajdaki kimlikler son mesajda da var. Ardışık mesajlar ≥ 0.9 s aralıklı (en çok saniyede bir).
5. `navigation/survey_route` en az bir kez; `telemetry/status`'ta `autonomous` görülür.
6. Sonradan bağlanan istemci `mission/status` ve `mission/survey_status`'u retained alır, `perception/ground_anomalies`'i almaz.
7. Kapanış kontrolü (test_sim_hazard ile aynı dar istisnalar). 3 tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_GATEWAY_001
- Tarih/saat: 2026-11-23
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/gateway-r9-anomalies`
- Container image / config: `ika-r8` konteyneri (`ika-dev-sim`, ağ `none`); broker `eclipse-mosquitto:2.0.18`, `--network container:ika-r8` ile yalnız simülasyon konteynerinin ağ alanında (dışarıya port açılmaz), kimlik doğrulamasız (yalnız test).
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition
- MQTT sözleşmesi 1.1.0, payload 1.0.0 (değişmedi)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (3/3, 2026-11-23, `feature/gateway-r9-anomalies` `e1b3b74` + bu test; eşikler değişmedi).

| Koşu | Duvar süresi | Geçersiz | `mission/status` | Tarama sonu | Anomali mesajı / en küçük aralık | En yakın hata | Sonradan bağlanan istemci (retained) |
|---|---|---|---|---|---|---|---|
| r9g1 | 764 s | 0 / 2 510 | `created → accepted → running … → completed` | `partial` madde 7 (0.08 m² yalnız keep-out üzerinden) | 5 / 0.98 s | 0.16 m | status, survey_status, survey_route, battery, telemetry status; anomali yok |
| r9g2 | 642 s | 0 / 2 105 | `accepted → running … → completed` | `partial` madde 7 (0.08 m²) | 5 / 0.97 s | 0.13 m | aynı |
| r9g3 | 746 s | 0 / 2 451 | `accepted → running … → completed` | `partial` madde 7 (0.12 m²) | 5 / 0.97 s | 0.17 m | aynı |

- Her koşuda aynı `message_id` iki kez gönderildi; `accepted` tam bir kez görüldü, ikinci komut çalışmadı.
- Keep-out içinde gövde 0.00 m² (her koşu); `hazard_replan 1`; anomali kimlikleri kararlı (`anomaly-001` ilk ve son mesajda).
- `navigation/survey_route` 6 revizyon, `telemetry/status`'ta `autonomous` görüldü.
- r9g1'de ilk durum `created`: Gateway, Nav2/SurveyArea hedefi kabul edilene kadar görevi 2 s'de bir `created` olarak yeniden yayınlar (şemada geçerli durum; madde 2 sırayı `accepted`'tan önce denetler).
- Kapanış denetimi temiz. Broker yalnız `ika-r8` ağ alanında (`--network container:ika-r8`), kimlik doğrulamasız; gerçek broker ayarı (kimlik, TLS, kalıcılık) bu deneyin kapsamı dışında.
- Açık (R12): broker yeniden başlarsa retained mesajlar kaybolur; Gateway bağlantı dönünce son görev/tarama durumunu, rotayı ve anomali listesini kendiliğinden yeniden göndermiyor (yalnız etkin görev 2 s'de bir).

- Simülasyondur; dedektör performansı, güvenlik veya temizlik iddiası değildir. Anomali, onaylanmış mayın değil, şüpheli belirtidir.
