# EXP_NAV_003 — "Afallama": engelin dibinde kalan araç geri çıkabilsin

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam (gece boyunca onaysız çalışma talimatı): "Sabaha kadar bu otonomiyi düzgünleştirmeye çalış, tank hemen afallayıp hareket edemiyor."

### Kanıt (değişiklikten önce)

İki gece koşusunda aynı kilitlenme görüldü:

- EXP_TERRAIN_008 eğim koşusu 1;
- EXP_TERRAIN_008 dağ koşusu 7: `~/ika_r18_runs/night/t008m/test_sim_terrain_mountain/7.log`. İnişte, (3.9, −10.0)'daki bir engelin dibinde. Konum hatası o an 0.37 m.

Kilitlenme şöyle oluşuyor. Aracın şişirilmiş gövde izi (0.1 m pay) bir geçilmez hücreye değdiği an:

- Kontrolcü (RPP) her döngüde "collision ahead" diyor. Bu denetim aracın **bulunduğu** konumdan başlıyor.
- Nav2 kurtarmaları anında düşüyor:
  - `Spin`: "Collision Ahead - Exiting Spin";
  - `BackUp`: "Collision Ahead - Exiting DriveOnHeading".
  - Humble `DriveOnHeading::isCollisionFree` ve `Spin::isCollisionFree` benzetimin ilk adımında aracın bugünkü pozunu denetliyor: `/opt/ros/humble/include/nav2_behaviors/plugins/drive_on_heading.hpp`.
- Altı deneme sonra hedef `ABORTED`. Araç yerinden hiç oynamıyor.

Oysa aracın kendi güvenlik zinciri (`rover_vehicle` harita kapısı) tam bu durum için tasarlandı. Bir hareketin yalnız **bugünkü gövde izinin dışına** süpürdüğü hücrelere bakar (`swept_points`), dolayısıyla öndeki engelden geri çıkmaya izin verir. Nav2'nin kendi denetimi bu izni kullandırmıyor.

## Değişiklik (tek değişken)

- `nav2_simulation.yaml` `behavior_server.simulate_ahead_time`: 2.0 → **0.0**.
- Etkisi:
  - Nav2'nin `Spin` / `BackUp` / `DriveOnHeading` davranışları kendi çarpışma benzetimini yapmaz;
  - çarpışma denetimini aracın güvenlik zinciri yapar:
    - harita kapısı: geri ve dönüş süpürmesi, haritadaki geçilmez hücreler;
    - ön durdurma bölgesi: ileri, tarama;
    - devrilme bekçisi.
- Kontrolcü (RPP) çarpışma denetimi, planlayıcı ve maliyet haritaları **değişmez**.
- Yalnız simülasyon dosyası. Fiziksel profil bu değişikliği almaz; Oğuzhan karar verene kadar varsayılan değildir.

### Yeni test `test_sim_nav_escape.py`

- Dünya değişmedi. Basamak şeridindeki 0.25 m'lik blok `step_25` (x 20–23, y 49.5–52.5).
- Araç (19.05, 51.0)'da bloğa dönük doğar: gövde burnu bloğa 0.30 m, ön modül yer tutucusu 0.10 m uzakta. Şişirilmiş iz ile basamak tehlikesi örtüşür.
- a) 4 m arkadaki (15.0, 51.0) hedefe `SUCCEEDED`, gerçek konumla ≤ 0.6 m.
- `lane_course` yeni seçenekler aldı: `start_pose`, `goal_xy`, `return: False`. Eski şerit testleri değişmedi.

**Mayın kuralı:** blok yalnız bir engel; "geçilebilir / geri çıkılabilir" yalnız hareket iznidir.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-04 04:45). Koşu sonrası değişmez.

1. **Taban** (`feature/nav-escape`, test commit'i, davranış sunucusu bugünkü gibi) ×2, keşif, sayılmaz.
   - Beklenen: `ABORTED`, araç yerinden çıkamaz (kilitlenme yeniden üretiliyor).
   - Taban geçerse senaryo kilitlenmeyi üretmiyor demektir. Aday koşulmaz ve bu yazılır.
2. **Aday** (`simulate_ahead_time: 0.0`) ×5: **≥ 4/5 `PASSED`**.
3. Bilgi amaçlı: kaç kurtarma denemesinden sonra çıktığı (`backup completed`), ön durdurma ve harita kapısı satırları.

Gerileme denetimi bu gece yapılamaz (Gazebo sırası: EXP_TERRAIN_009, EXP_TERRAIN_011). Bu yüzden:

- aday `develop`'a varsayılan olarak **gitmez**, `origin/feature/nav-escape`'te Oğuzhan'ın kararını bekler;
- benimsenirse önce gerileme serisi koşulur: negatif parkur (uçurum kenarında geri gitme), eğim, dağ.

## Ortam

- Experiment ID: EXP_NAV_003
- Tarih: 2026-12-04 sabaha karşı –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece onaysız çalışma talimatı)
- Dal: `feature/nav-escape` (`feature/roll-stop` üstüne): önce test commit'i (taban), sonra parametre commit'i (aday).
- Makine: Ubuntu 22.04.5, yerli Humble, Gazebo Fortress; `IKA_SIM_NATIVE=1 scripts/run_sim_repeats.sh`. Test kaynak dosyadan koşar, derleme gerekmez.
- Fiziksel donanım: yok.

## Sonuçlar

`~/ika_r18_runs/night/t003b` (taban) ve `t003c` (aday). Sapma: taban `37aa94c`'de koşuldu (test commit'i + köprü kapalı). Blokta köprünün rolü yok; aday `9efe7b5` = taban + yalnız `simulate_ahead_time: 0.0`.

### 1. Taban ×2 (keşif): **0/2**, kilitlenme yeniden üretildi

- İki koşuda da araç yerinden hiç kıpırdamadı. Hedef 44–48 s'de `ABORTED`.
- RPP her döngüde "collision ahead" dedi.
- `Spin` ve `BackUp` anında "Collision Ahead" ile düştü (koşu başına 5 kez).

### 2. Aday ×5: **0/5 `PASSED`** — ölçüt düştü, aday benimsenmedi

- Nav2 katmanı açıldı: "Collision Ahead" **0** kez; `Spin` ve `BackUp` artık komut verdi.
- Ama araç yine kıpırdamadı. Bu sefer aracın kendi harita kapısı kesti (her koşuda aynı):
  - dönüş: `map gate: turn zeroed (mapped obstacle in the turning sweep at (0.8, 0.2))`, 3 kez. Blok önündeki basamak hücreleri dönüş süpürmesinde;
  - geri: `map gate: reverse zeroed (unobserved ground behind)`, 2 kez. Araç burada doğdu, arkasını hiç görmedi. Görülmemiş zemine geri gitmeye izin yok.
- `Spin` ve `BackUp` süre aşımıyla düştü; 6 denemede `ABORTED` (koşu başı ~185 s).

### Sonuç

"Afallama" üç katmanlı:

1. Nav2 kurtarmaları bulunduğu pozu denetliyor. Bu aday bunu kaldırıyor.
2. Aracın harita kapısı dönüş süpürmesinde geçilmez hücre görünce dönüşü kesiyor (doğru davranış: dönerken çarpar).
3. Aracın harita kapısı görülmemiş zemine geri gitmeyi kesiyor (doğru davranış: arkada çukur olabilir).

Bu testte araç doğduğu yerde başladığı için 3. katman gerçek sürüşten serttir. Gerçekte araç oraya ileri sürerek gelir ve arkası sürülmüş zemin sayılır.

Sonraki deney (Oğuzhan'ın kararıyla):

- **senaryo:** araç oraya sürerek gelsin. Arkası görülmüş olur, 3. katman gerçekçi çalışır. Şişirilmiş izin engele değmesi gerçekte konum kaymasıyla oluyor (dağ koşusu 7: 0.37 m);
- **davranış:** kilitlenince geldiği yoldan geri çekilen bir kurtarma. Yalnız sürülmüş hücrelerden geçer; harita kapısının mantığıyla uyumlu.

Aday `origin/feature/nav-escape2`'de duruyor; varsayılan değil.

## Oğuzhan'ın gördüğü senaryo (2026-12-04 sabah)

Oğuzhan Elmas: "rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti."

- Bu senaryo bu deneyin blok senaryosu değil: araç engelin dibinde değil, rampaya hedef verilince duruyor, dönüyor ve görev iptal oluyor.
- Olası açıklamalar (henüz yeniden üretilmedi):
  - rampa başı ya da tepesi haritada geçilmez görünüyor (basamak, gölge ya da dik hücre), plan bulunamıyor;
  - Nav2 kurtarma ağacı dönüyor (`Spin`) ve vazgeçiyor;
  - ya da hedefe ısrar kuralı (EXP_NAV_002) "en yakın ulaşılabilir nokta"ya dönüp gerekçe koduyla bitiriyor.
- Sonraki deney bu senaryoyu yeniden üretir: hangi rampa, hangi yön, gerekçe kodu ne.
