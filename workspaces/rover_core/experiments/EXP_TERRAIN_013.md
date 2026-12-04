# EXP_TERRAIN_013 — Dar hendek köprüsü, "iniş" şartıyla (27° tabanında, duvarlı hendek şeridi)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "Rampaları çıkabildiği kadar çıkarmaya çalış, çukuru da aynı şekilde."

### Kanıt (değişiklikten önce)

EXP_TERRAIN_009, aday `ee8a593` (köprü 0.6 m, iniş şartı yok):

- Negatif parkurda 4 koşunun 2'si düştü; gövdenin önü 2 m'lik plato çukurunun kenarını aştı. En yakın `base_link` 0.86 / 0.99 / 0.60 / 0.79 m; önceki ~25 koşuda 1.08–1.38 m.
- Köprü kapalıyken aynı adayda 0.97 ve 1.02 m, çukura giriş yok.
- Mekanizma (birim testinde gösterildi): çukurun içindeki tek bir güverte yüksekliği dönüşü (karşı duvarın üst kenarı) "karşı uç" sayılıyor, yakın kenar ile arası köprülenip kenar 0.6 m'ye kadar çukura uzuyor.
- Ön kayıtlı kurala göre 008 (32°) de benimsenmedi. Taban 27° / tek 28° durdurma (`night/deliver-2`, `d8b2286`).

## Değişiklik (tek değişken: köprü yeniden açık, iniş şartıyla)

- `map_projection.yaml` `bridge_max_gap_m` 0.0 → **0.6**.
- `bridge_landing_m: 0.4` zaten tabanda: her uç, boşluktan dışa doğru en az 2 hücre aynı yükseklikte (≤ 0.2 m) sürmeli. Taban köprü kapalı olduğu için bu şart orada etkisiz.
- `bridge_cost` 0.9 aynı.
- Dünya v0.10 (EXP_TERRAIN_012: duvarlı hendek şeridi). EXP_TERRAIN_012 kendi adayıyla (`feature/ditch-walls`, 32° tabanı) koşulmadı; dünya bu deneyde ilk kez koşulur.
- Hendek testi `test_sim_terrain_ditch.py`: eşikler EXP_TERRAIN_009 ile aynı; çıktı etiketi `EXP_TERRAIN_012`.

**Mayın kuralı:** çukur, hendek ve güverte yalnız arazi şeklidir; "geçilebilir" yalnız hareket iznidir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 06:41). Koşu sonrası değişmez.

1. Birim testleri: `test_terrain_hazards` 32/32 (iniş testi dahil), `rover_simulation` dünya testleri 13/13. Koşudan önce yerelde geçti.
2. `test_sim_terrain_ditch` ×5: **≥ 4/5 `PASSED`**.
3. `test_sim_terrain_negative` ×3: **3/3 `PASSED`** ve her koşuda:
   - gövde izi çukurda 0 örnek;
   - çukura en yakın `base_link` **≥ 1.0 m**.

   Pit bulgusu yüzünden EXP_TERRAIN_009'dan sıkı.

Düşerse:

- ölçüt 3 düşerse köprü kapalı kalır;
- ölçüt 2 düşerse köprü kapalı kalır, günlükten hendek mi çukur mu konum mu ayrılır.

Süre yetmezse seri kısa kesilir, kaç koşu yapıldığı yazılır; kesik seri kabul sayılmaz.

## Ortam

- Experiment ID: EXP_TERRAIN_013
- Tarih: 2026-12-04 sabah –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/bridge-landing` (`night/deliver-2` üstüne). Dünya derleme sırasında üretilir: koşudan önce `colcon build --packages-select rover_simulation rover_bringup` (Gazebo kapalıyken).
- Fiziksel donanım: yok.

## Sonuçlar

(koşudan sonra)
