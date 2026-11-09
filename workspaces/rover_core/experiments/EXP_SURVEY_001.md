# EXP_SURVEY_001 — R13 dilim 1: SurveyArea ile sınırlı alan taraması ve kanıt durumu

## Deney Başlığı

MVP R13 dilim 1: `rover_survey` `survey_manager` (SurveyArea eylemi `survey_area`), politika `survey-policy-v0.1` (`rover_survey/config/survey_simulation.yaml`), Nav2 zinciri (R8) ve sentetik zemin dedektörü (R3) ile Gazebo'da poligon taraması.

## Hipotez

Eşikler koşudan önce `rover_bringup/test/test_sim_survey.py` içinde sabitlendi:

1. Kendini kesen (papyon) poligon, `wgs84` çerçeveli poligon ve alt sınırın altındaki alan reddedilir.
2. Başlangıcın güneydoğusundaki 4 × 3 m poligon (x 1..5, y −3..0; engel ve inert hedef yok) için eylem SUCCEEDED; faz `completed` ya da `partial`; istenen alan 12.0 m²; geçerli taranan / ulaşılabilir ≥ **0.90**; bozulmuş / ulaşılabilir ≤ **0.05**; erişilemeyen / istenen ≤ **0.10**; şüpheli küme **0** (alanda hedef yok); detay "safe/clear" demez.
3. `/mapping/survey_state` `map` çerçevesinde, politika sürümünü taşır, yalnız roverın atayabileceği dört durumu içerir; rota `map`'te, şerit aralığı ≤ politika aralığı (swath × (1 − bindirme) = 0.9 m).
4. Tarama boyunca `/cmd_vel`'in tek yayıncısı `collision_monitor`.

## Ortam

Gazebo

- Experiment ID: EXP_SURVEY_001
- Tarih/saat: 2026-11-11 (yerel saat geride)
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch / dirty state: `feature/r13-survey-slice1` (`develop` `00caab6` + değişiklikler, commit öncesi)
- Container image / config: `ika-dev-sim:latest` `4690f94ab62b`; `survey_simulation.yaml` (`survey-policy-v0.1`), `nav2_simulation.yaml`, `sandbox_v0.6`, `synthetic_ground_targets.yaml` (`ika_survey_field_inert_v0.1`, hata enjeksiyonu kapalı)
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition
- Dataset version (varsa): yok

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Dedektör: tek mantıksal başlık, sentetik (R3); swath 1.0 m **yer tutucu**
- Digital-twin fidelity: L1

## Prosedür

1. `colcon test --packages-select rover_bringup --ctest-args -R test_sim_survey` (`sim.launch.py headless:=true navigation:=true`).
2. Nav2 `lifecycle_manager_navigation/is_active` true olana kadar beklenir.
3. Geçersiz poligonlar, ardından tarama poligonu gönderilir; sonuç, son durum, ızgara ve rota kaydedilir.

## Sonuç

- Koşu (tam düzeltilmiş sürüm): **PASSED** (3/3 + kapanış).
- Önceki iki koşu başarısızdı ve iki gerçek kusur buldu: (1) test Nav2 etkinleşmeden başlamıştı ve tarama düğümü Nav2'nin hedef **reddini** "erişilemez alan" saymıştı → düğüm artık Nav2 etkin değilse `NAV2_UNAVAILABLE`, ret olursa `NAV2_REJECTED` ile durur, yalnız gerçek planlama/sürüş başarısızlığı erişilemez yapar; (2) dedektör okumaları "şu an" damgalı, EKF `odom` TF'si birkaç ms geride → her örnek "poz yok" sayıldı (721/722) → okumalar TF yetişene kadar kuyrukta bekletilip kendi anlarındaki pozla işleniyor (bayatlık geliş anında ölçülür). Eşikler değiştirilmedi.
- Simülasyondur; dedektör performansı, güvenlik veya temizlik iddiası değildir. `scanned_no_indication` güvenli demek değildir.

## Ölçümler

| Metrik | Değer | Eşik |
| --- | --- | --- |
| Geçersiz poligonlar | papyon, `wgs84`, 0.125 m² reddedildi | ret |
| Sonuç | SUCCEEDED, `completed`, `ALL_REACHABLE_CELLS_VISITED` | completed/partial |
| Alanlar (m²) | istenen 12.00, ulaşılabilir 12.00, geçerli 12.00, bozulmuş 0, bilinmeyen 0, erişilemeyen 0 | ≥ 0.90 / ≤ 0.05 / ≤ 0.10 |
| Dedektör örnekleri | 749 geçerli, 0 geçersiz, 0 belirti | — |
| Şeritler | 4 şerit, 8 Nav2 hedefi, aralık 0.75 m (≤ 0.9) | ≤ 0.9 m |
| Süre | 257 s duvar (headless, gerçek zaman oranı ~0.35) | 900 s |
| Canlı GUI sim, Ground Station API ("Alan tarama" yolu) | `running` → `completed`, faz `partial` (`PARTIAL_UNSCANNED_OR_UNREACHABLE`), geçerli 11.68 / 12.00 m², bilinmeyen 0.32 m² (%2.7 > %2 eşiği), 93 s; durum `autonomous`; rota MQTT'de revizyon 1, 8 nokta; backend reddi 0 | — |

## Sınırlar ve açık kabul kriterleri

- **R13 kabul 3 (pivot/geri gitme taranmamış zemini süpürmemeli) açık:** şerit uçlarında Regulated Pure Pursuit yerinde döner ve gövde köşeleri henüz dedektörün geçmediği zemini süpürebilir; GUI koşusundaki %2.7 kalıntı da şerit geçişlerinden. Dilim 2.
- Belirti → yalnız `suspected_hazard` hücreleri; keep-out ve yeniden planlama R14.
- Dedektör yüksekliği okumada yok (1.4.0); `ground_detector_link` ile `base_link`'in harita pozundan, palet temas düzlemine göre türetiliyor.
- Harita kaydet/geri yükle (R6'dan taşınan) yok.
