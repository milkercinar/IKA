# EXP_GCS_003 — Aynı backend, iki sağlayıcı: Fake Rover ve Gazebo Gateway (sağlayıcı eşitliği)

## Deney Başlığı

MVP R10 kabul ölçütü 1: "Fake Rover'dan Gazebo Gateway'e geçişte UI/backend kodu değişmiyor." Zeynep'in değişmemiş backend'i önce Fake Rover'a (`rover_mock` standalone, Zeynep'in), sonra Gazebo Gateway'e bağlanır. İkisine de `scripts/gcs_backend_drive.py` ile HTTP üzerinden aynı istek dizisi gönderilir:

1. backend'in kendi reddettikleri (WGS84 → 409, 2 köşe → 422);
2. tarama, bitene kadar;
3. ikinci tarama, 20 s sonra durdurulur;
4. git (2.0, −1.5), sonra eve dön.

Yalnız sağlayıcıdan bağımsız ölçütler değerlendirilir. Gerçek konum (anomali/varış hatası) Fake Rover'da yok; Gazebo tarafında EXP_GCS_001/002 ölçüyor. Tarayıcı/React arayüzü kapsam dışıdır (ölçütün "UI" yarısı Zeynep'in elle gösterimiyle).

## Hipotez

Ölçütler `scripts/gcs_backend_drive.py` içinde koşudan önce sabitlendi (2026-11-24). Her iki sağlayıcıda, backend ve sürücü kodu aynıyken:

1. 409 / 422 ret kodları.
2. Tarama `completed`, `failed` yok; tarama sonu `completed` ya da `partial`. Görev olaylarında `command_sent`, `mission_state`, `survey_phase` var; şüpheli nokta sayısı > 0 ise `survey_hazard` olayı da var.
3. Durdurulan tarama ≤ 15 s içinde `cancelled`, tarama sonu `cancelled`.
4. Git ve eve dön `completed`.
5. Reddedilen `invalid_json` / `schema_invalid` / `rover_id_mismatch` 0.
6. Olay kaydında "safe / clear / cleared / mine-free / güvenli / temiz / mayınsız" yok (backend'in "güvenli demek değil" olumsuzlaması hariç).

Fake Rover: `--scenario repeated_anomaly --seed 42 --time-scale 1 --home 0,0`. Gazebo: EXP_GCS_001 düzeni (`home_xy` 0,0). İki sağlayıcıda da `--stop-after 1` (görev `running` olduktan 1 s sonra durdur). Her sağlayıcı 3 tekrar.

Yöntem düzeltmeleri (sayılmayan denemeler, ölçütler değişmedi):

- Deneme 0a: Fake Rover açılmadı. Konteyner ortamındaki `ROVER_MODE=gazebo`, `.env`'i ezdi; `ROVER_MODE=fake` açıkça verildi. Sürücü yanıt alamadığı komutta 30 dk bekledi; artık yanıtsız komutu 120 s sonra bırakıyor (daha sıkı).
- Deneme 0b: `--time-scale 4` ve `--stop-after 20` ile Fake Rover taramayı 4.6 s'de bitirdi, durdurma hiç gönderilmedi. 2.8 m yüksekliğindeki poligonda Fake Rover 2 m şerit aralığıyla tek şerit planlıyor. Sağlayıcıdan bağımsız kalsın diye ikisinde de gerçek hız ve `--stop-after 1` seçildi.

## Ortam

- Experiment ID: EXP_GCS_003
- Tarih/saat: 2026-11-24
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas; backend ve Fake Rover sahibi Zeynep Çakır (kodları değiştirilmedi)
- Git commit / branch: `feature/r12-lidar-loss` (`origin/develop` `9253a7d` üstüne)
- Container image / config: `ika-r8` (`ika-dev-sim`), backend/Fake Rover bağımlılıkları `/tmp/gsdeps` (EXP_GCS_001). Fake Rover için ayrı kök dizin: depo `compatibility/`, `interfaces/`, kaynaklar ve `compatibility/env/zeynep.env.example`'dan üretilmiş `.env` (`ROVER_ID=ika-test-rover`, kimliksiz broker). Broker `eclipse-mosquitto:2.0.18`.
- MQTT sözleşmesi 1.1.0, payload 1.0.0

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: Fake (L0) ve Gazebo (L1)

## Sonuç

Düzeltme öncesi: FAILED, iki sağlayıcıda da ayrı bir kusur bulundu. Backend kodu değişmeden iki sağlayıcıya bağlandı (ölçüt 1'in backend yarısı sağlandı), ama sağlayıcılar aynı davranmadı.

| Koşu | Sağlayıcı | 409/422 | Tarama | Durdurulan tarama | Git / eve dön | Reddedilen | Başarısız ölçüt |
|---|---|---|---|---|---|---|---|
| f1–f3 | Fake Rover | evet | `completed` / `completed` `ALL_REACHABLE_CELLS_VISITED`, 16.2 s, belirti 1 | 0.5 s'de `completed` (durdurma gönderilemedi) | `completed` | 0 | 3 (durdurma) |
| z1 | Gazebo | evet | `completed` / `partial` madde 7, 634 s | 1.5 s'de `cancelled`, tarama `cancelled` | `completed` | 0 | — |
| z2–z3 | Gazebo | evet | `completed` / `partial` madde 7, 631–711 s | 1.5 s'de `cancelled`, **tarama durumu hiç gelmedi** | `completed` | 0 | 3 (tarama sonu) |

Bulgu 1 (Fake Rover, Zeynep'in kodu, değiştirilmedi; `_shared/HANDOFF.md`): keep-out yeniden planlaması rotadaki noktaları siliyor. Rota bitince tamamlama kodu kapsamaya bakmadan `ALL_REACHABLE_CELLS_VISITED` oluyor. Çevrimdışı yeniden üretme:

- tarama 1'de bilinmeyen 0.7 m², ilerleme %82.5;
- hemen ardından aynı poligonda 0.1 s sim'de bitiş, bilinmeyen 2.8 m², ilerleme %30.

Gazebo aynı durumu `partial` ve gerekçeyle bitiriyor.

Bulgu 2 (Gazebo Gateway, Rover Core): tarama düğümü ilk durumunu göndermeden durdurulan taramada Gateway hiç `mission/survey_status` göndermiyordu. Backend'in anlık görüntüsünde önceki görevin `partial` tarama durumu "en son" olarak kalıyordu; arayüz eski taramayı güncel gibi gösterebilirdi. Düzeltme aynı dalda: geçici `cancelled`/`failed` tarama durumu. Taranmış sayılan zemin yok, bütün alan bilinmeyen. Doğrulaması aşağıda.

Düzeltme sonrası (Gazebo, `gcs_backend_drive.py` aynı ölçütler, z4–z6): 3/3 PASSED. 1 s sonra durdurulan taramada backend `cancelled` tarama durumunu aldı (geçici durum: ilerleme 0, geçerli 0, bütün alan bilinmeyen). Regresyon aynı kodla: EXP_GATEWAY_003 PASSED (0.1 s `cancelled`, 3.1 s durma, kayma 0.000 m; tarama `cancelled` gerçek alanlarla), EXP_GATEWAY_001 PASSED (anomali hatası 0.17 m, en küçük aralık 0.98 s).

Sonuç (düzeltme sonrası): Gazebo tarafı ölçütlerin hepsini geçiyor. Fake Rover tarafı Bulgu 1 düzelene kadar ölçüt 3'te kalıyor (Zeynep). R10 ölçüt 1'in backend yarısı sağlandı: backend kodu iki sağlayıcı arasında değişmedi.

Ortak olan (6/6 koşu): ret kodları, görev yaşam döngüsü kelimeleri, olay türleri, reddedilen 0, yasak sözcük 0, `rover_silent` 0.

- Sağlayıcı eşitliği yalnız dış sözleşme davranışıdır. Fake Rover'ın tarama ve belirti değerleri sentetiktir; dedektör başarımı, güvenlik veya temizlik iddiası değildir.
