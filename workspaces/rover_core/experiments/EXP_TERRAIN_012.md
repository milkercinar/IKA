# EXP_TERRAIN_012 — Hendek şeridi duvarlı: tek yol hendek ve çukurdan (dünya v0.10)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "Rampaları çıkabildiği kadar çıkarmaya çalış, çukuru da aynı şekilde."

### Kanıt (değişiklikten önce)

EXP_TERRAIN_009 `test_sim_terrain_ditch` koşu 1 (2026-12-04 04:58, `~/ika_r18_runs/night/t009/test_sim_terrain_ditch/1.log`) düştü. Ancak düşen şey köprü değil, parkurun kendisi:

- Araç güverteye hiç çıkmadı (en büyük yalpa/yunuslama 0.0°).
- Güvertenin yanından zeminde dolaştı ve güvertenin doğu ucunun yanında, hedefe 2.74 m kala durdu (`ABORTED`).
- Sebep: hedefe ısrar kuralı (EXP_NAV_002) yol bulamayınca hedefin 5 m içindeki en yakın ulaşılabilir noktaya gider. Güverte 3 m geniş, yanları açık; o nokta güvertenin yanındaki zemin oldu. "Tek yol hendek ve çukurdan" iddiası v0.9'da yanlıştı.
- Ayrıca şerit açık düzlükte: GLIM başta dejenere oldu (gözlenebilirlik 0.2 < 1.0), ölü hesap 1.8 m'ye kadar sürdü, konum hatası en çok 2.65 m.

Bu yüzden EXP_TERRAIN_009 ölçüt 2'nin (hendek ×5) serisi 1. koşudan sonra kesildi; aynı parkurla kalan koşular aynı sonucu verirdi.

## Değişiklik (tek değişken: hendek şeridinin duvarları, dünya v0.10)

- `rough_terrain.yaml` `ditch_field.enclosure: {pocket_m: 4.5, height_m: 1.1, thickness_m: 0.3}`.
- Duvarlar:
  - güverte yanlarına bitişik (yanlarda düşüş yok);
  - doğu ucunda bir duvar;
  - başlangıç cebinin (rampanın 4.5 m batısı) çevresinde.
- v0.9'un çukur yan duvarları kalktı; yerlerini tam boy duvarlar aldı. Başka hiçbir nesne değişmedi (birim testi: bayt bayt aynı).
- Ulaşılabilen tek zemin başlangıç cebi. Hedeften ~17 m uzakta, 5 m'lik "en yakın nokta" kuralının dışında.
- Duvarlar LiDAR'a tutunacak yüzey de verir.
- `test_sim_terrain_ditch.py`: eşikler aynı (EXP_TERRAIN_009). Yalnız etiket `EXP_TERRAIN_012` ve açıklama değişti.

Köprü (EXP_TERRAIN_009) ve harita değişmedi.

**Mayın kuralı:** çukur, hendek ve güverte yalnız arazi şeklidir; "geçilebilir" yalnız hareket iznidir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 05:02). Koşu sonrası değişmez.

1. `rover_simulation` dünya birim testleri hatasız (13 test; 05:02'de yerelde 13/13).
2. `test_sim_terrain_ditch` ×5: **≥ 4/5 `PASSED`**:
   - a) hendeğin üstünden ve çukurun içinden hedefe, b) geri başlangıca;
   - `SUCCEEDED`, gerçek konumla ≤ 0.6 m.
3. Bilgi amaçlı: en büyük konum hatası, hendek geçişindeki en büyük yunuslama, çukurdaki en düşük z.

Düşerse:

- köprü bu haliyle benimsenmez;
- günlükten ayrılır: hendek mi, çukur mu, konum mu.

Süre yetmezse seri kısa kesilir; kaç koşu yapıldığı yazılır ve kabul sayılmaz.

## Ortam

- Experiment ID: EXP_TERRAIN_012
- Tarih: 2026-12-04 sabaha karşı –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/ditch-walls` (`feature/roll-stop` üstüne). Dünya derleme sırasında üretilir: koşudan önce `colcon build --packages-select rover_simulation rover_bringup` (Gazebo kapalıyken).
- Fiziksel donanım: yok.

## Sonuçlar

**Kendi adayıyla koşulmadı (2026-12-04 06:15).**

- Köprü EXP_TERRAIN_009'un çukur bulgusu yüzünden kapatıldı. Kapalı köprüyle hendek parkuru bir şey sınamazdı.
- Duvarlı dünya v0.10 teslim dalında duruyor. İlk kez EXP_TERRAIN_013'te (köprü + iniş şartı, 27° tabanı) koşuluyor.
