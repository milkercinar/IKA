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

`~/ika_r18_runs/night/t013` (r12 `a0e326c`'de, dünya v0.10 06:59'da derlendi).

### Ölçüt 1: birim testleri

32/32 ve 13/13, koşudan önce geçti.

### Ölçüt 2: hendek ×5 — **2 koşuda 0/2, ölçüt düştü**. Seri 2. koşudan sonra kesildi (07:10)

- İki düşüş sonrası kalan 3 koşu 4/5'e ulaşamazdı. Bu yüzden sonucu değiştiremezdi.
- Negatif ×3 (ölçüt 3) koşulmadı. Köprü bu deneyle zaten benimsenmiyor.

| Koşu | a) hedefe | b) geri | Aracın durduğu yer | Konum hatası (en çok) |
|---|---|---|---|---|
| 1 | `ABORTED`, hedefe 9.95 m | `SUCCEEDED`, 0.15 m | `base_link` x 146.13: hendeğin (145.84–146.14) tam üstünde | 0.67 m (dönüşte) |
| 2 | `ABORTED`, hedefe 9.34 m | `ABORTED`, 9.74 m | `base_link` x 146.74: palet ortası B güvertesinde, gövde arka ucu (x −0.7) hendeğin son 0.1 m'sinde | 0.12 m |

**Hendek bu deneyde geçildi; düşüren şey çukur.**

Köprü hendeği açtı:

- planlayıcı hendekten geçen yol verdi;
- araç hendeği aştı: koşu 2'de palet ortası 0.6 m ötede B güvertesinde, en büyük yunuslama 10°.

Düşüren şey çukurun (20° iniş) başındaki "gölge":

- Her iki koşuda B güvertesindeyken planlayıcı hedefe yol bulamadı. Önce `GridBased` (0.5 m), sonra `GridBasedApproach` (5 m) da düştü ("failed to create plan with tolerance 5.00").
- Çukur hücrelerinin %17–18'i geçilmez.
- Görüş geometrisi:
  - LiDAR güverteden ~0.59 m yüksekte (`sandbox_dimensions.yaml` `lidar_link` z 0.466 + `base_link` 0.12; yer tutucu);
  - 20°'lik bir iniş ancak LiDAR kenara `0.59 / tan 20° ≈ 1.6 m`'den yakınken görülür;
  - daha uzaktan iniş yüzeyi hiç dönüş vermez ve **gölge** sayılır (geçilmez; uçurum ile ayırt edilemez).
- Araç kenara ~2.9 m'deydi (LiDAR ~2.2 m).
- Hedef (156.08) çukur kenarından (149.64) 6.4 m ötede. "Hedefe en yakın ulaşılabilir nokta" kuralı yalnız 5 m'lik kareye bakıyor. Kenara yaklaşıp bakacak bir hedef bulunamadı; araç yerinde kaldı.

Koşu 2'deki b) düşüşü ayrı bir bulgu:

- B güvertesinde 180° dönerken harita kapısı dönüşü kesti: "turn zeroed (mapped obstacle in the turning sweep at (9.0, 0.4))". Bu nokta hendek hücresi, aracın arka köşesinin süpürdüğü yer.
- Hendek, araç geçtikten sonra o satırda yeniden geçilmez görünüyor (köprü düştü ya da basamak). Hangisi olduğu günlükten ayrılamadı. Katman dökümüyle (`debug_dir`) bakılacak.

Ölçüt 3 (negatif ×3) koşulmadı.

### Karar

- Ön kayıtlı kurala göre köprü **kapalı kalır** (`night/deliver-2`'de `bridge_max_gap_m: 0.0`).
- İniş şartı (`bridge_landing_m: 0.4`) birim testli olarak tabanda kalır; köprü kapalıyken etkisiz.
- Sonraki deney EXP_TERRAIN_014: aynı aday + "yaklaşıp bak" (yaklaşma toleransı 5 → 10 m).
