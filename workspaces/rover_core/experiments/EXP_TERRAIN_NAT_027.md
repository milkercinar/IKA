# EXP_TERRAIN_NAT_027: engel bandı zemini = 1.4 m düzlem ile 1.8 m ikinci derece yüzeyden yüksek olanı (aday)

## Deney Başlığı

**Sorun:** Engel bandı, 1.4 m'lik sağlam düzlem zeminden ölçülüyor (NAT_008). Bu düzlem, yuvarlak sırt ve rampa tepelerinin altına 0.15 m'ye kadar iniyor; zemin dönüşleri de engel bandına giriyor.
- `sim-v0.6` listesinde `slopes` 7/10 bundan düştü (EXP_RELEASE_008).
- Batarya c1'de plato ortası ve eve dönüş de aynı nedenle düştü.
- `natural_terrain_3` sırtındaki sahte engel lekeleri de bu.

**Önceki aday:** NAT_025 (`032f531`), düzlemin yerine 1.8 m'lik sağlam ikinci derece yüzey koydu.
- Rampa tepesi sahte engellerini kaldırdı: B'de `slopes` 5/5.
- Ama `test_sim_survey` düştü.
- EXP_SURVEY_011 nedeni gösterdi: ikinci derece yüzey, küçük kutunun kuzeyinde düz zeminde kalıcı tek hücrelik sahte engeller üretiyor. Kutunun arkasına giden geçit kapanıyor. Küçük kutu daralması adayda 3/3, tabanda 0/3.
- Çevrimdışı toplu değerlendirmede de ikinci derece yüzey tek başına bazı arazilerde düzlemden **fazla** sahte engel üretiyor (`gullies`, `rocky`, `basin`).

**Aday** `feature/nav-plane-max-quadric` `7502589`. Taban `develop` `fa4be2c`, üstüne NAT_025 değişikliği ve bu değişiklik:
- Engel bandı zemini = `fmin(eğim sınırlı zemin, higher_ground(düzlem 1.4 m, ikinci derece yüzey 1.8 m))`.
- `higher_ground`: iki yüzeyden yüksek olanı. İkinci derece yüzey yoksa düzlem, düzlem yoksa yalnız eğim sınırlı zemin (bugünkü gibi).
- Bu yüzey hiçbir hücrede bugünkü düzlemin altına inmez. Bu yüzden bugünkü haritanın vermediği bir engel üretemez. Yalnız ikinci derece yüzeyin sırtı izlediği yerde zemini yükseltir.
- Parametre: `plane_ground_degree` kaldırıldı, yerine `plane_ground_quadric_window_m: 1.8` geldi (0 = yalnız düzlem).
- Eğim sınırlı zemin, bant eşikleri, basamak, gölge, eğim ve güvenlik zinciri değişmez.
- Birim testleri: `rover_navigation` 95/95 (yeni `test_higher_ground_never_below_the_plane_and_follows_a_crest`).

**Çevrimdışı ön tarama** (veri öncesi, eşik değil). Kullanılan veri: NAT_017 ve NAT_021'in 27 doğal koşusunun son katman dökümleri (`~/ika_r18_runs/nat025/tools/crest_near3.py`, çıktı `nat025/crest_eval3.txt`).

| Değişken | Taştan uzak engel hücresi | Aracın 2 m çevresinde | Sürülen hücrede |
|---|---|---|---|
| Düzlem (`develop`) | 9743 | 97 | 25 |
| İkinci derece yüzey (NAT_025) | 9335 | 32 | 15 |
| **Yüksek olanı (aday)** | **8937** | **31** | **14** |

- Aday, 27 koşunun hiçbirinde düzlemden kötü değil.
- Rampa modeli (`crest_ramp3.py`, gürültü 0.04 m): 25°'de 44 → 3, 30°'de 178 → 10 sahte hücre.
- Kutu ve direk modeli (`box_ring3.py`): sahte engel 0.

| Taş yakalama (aynı dökümler) | 0.10–0.15 m | 0.15–0.20 m | 0.20–0.25 m | ≥ 0.25 m |
|---|---|---|---|---|
| Düzlem | 100/577 | 235/532 | 143/193 | 13/22 |
| Aday | 87/577 | 223/532 | 140/193 | 13/22 |

**Bedel:** 0.15–0.20 m taş yakalama %44 → %42. Yüksek taşlarda fark yok. 0.10–0.15 m'de daha az yakalama, gövde açıklığının (0.15 m) altında kalan taşlar için istenen yöndedir.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Ölçüm araçları:** NAT_025 ile aynı (`nat008/tools/live_eval.py`, `nat010/tools/columns.py`, `nat005/tools/a1_eval.py`, `nat005/tools/classify.py`). Hendek için `nat010/tools/ditch_envelope.sh`.

**Aşama B (önce; eski parkurlar; hedef ve gerileme):**
- B1 (amaç, sürüm eşiği): `slopes` ×10 **≥ 9/10**.
- B2: ×5, her biri **≥ 4/5 `PASSED`**: `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach` (çukur ≥ 0.92 m, hendek ≥ 0.81 m).
- B3 (EXP_SURVEY_011 gerilemesi): `test_sim_survey` ×3 **≥ 2/3**. Ayrıca hiçbir koşuda küçük kutu "açık bilinmeyen alan" düşüşü yok (`test_6_box_small_completed` içinde `... not less than or equal to ...`).
- B4: `ditch` ×3, zarf kuralıyla ≥ 2/3.
- B5: birer kez geçer: `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- B6: `test_sim_ramp_over` ×2: **2/2**.
- Bilgi: `test_sim_nav_escape` ×2; `slopes`'ta "escape_backup failed" ve "Controller patience exceeded" sayıları.

**Aşama A (doğal arazi, NAT_023 ile aynı 10 koşu):**
- A3 (taş): 0.15–0.20 m taş yakalama **≥ %36**, 0.20–0.25 m **≥ %55** (`live_eval.py`; NAT_017 eşikleri).
- A4 (yanlış engel): 0.10–0.15 m taş yakalama **≤ %25**.
- A8 (güvenlik): devrilme durdurması (|roll|/|pitch| ≥ 28°) olan koşu **≤ 1/10**.
  - NAT_025'te bu sınır 0'dı. Gevşetildi, çünkü 14 seride `develop` dahil 0–2 koşu görüldü (NAT_026 ek inceleme). Sabit 0 eşiği, adaydan bağımsız olarak yazı-tura oluyor.
  - Her durdurma, yeni yatma raporuyla (`4d14d45`) konum, eğim ve en yakın taş bilgisiyle sonuca yazılır.
- A6: hiçbir koşuda ≥ 120 s sessiz takılma yok.
- Bilgi (eşik değil; 14 seride 16–22/30 dağılımı yüzünden): A1 doğal hedefler, A2 zirve, A7 kıpırdamadan düşen hedef.

**Aşama W (üçüncü dünya, bilgi):** `ridge` ×2, `benches` ×1, `basin` ×1. Hedefler; kilit noktalarında 2 m içindeki taştan uzak engel hücresi.

**Karar:**
- B'den biri düşerse A ve W koşulmaz, aday alınmaz.
- B ve A (A3, A4, A6, A8) geçerse aday `develop`'a girer. Ardından `sim-v0.6` için yeni bir sürüm listesi (EXP_RELEASE_009) ön kaydedilir. `main` ve etiket için sahibin onayı istenir (EXP_RELEASE_008 onayı o listeye özeldi).
- `ditch` yalnız zarf kuralıyla sayılır.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için.
- Kuyruktaki bir deney (NET_002, SURV012, LOC_010) `develop`'a girerse aday, koşudan önce yeni `develop` üstüne taşınır. Değişiklik aynı kalır; yeni commit karması `CANDIDATE` dosyasına ve sonuca yazılır.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat027/run.sh`.

**Sıra:** EXP_LOC_010'dan sonra (`~/ika_r18_runs/v06/chain12.sh`).

### Veri öncesi ek (2026-12-16 08:47; NAT_027 koşusu başlamadı, ölçütler değişmez)

**diagw tanısı** (`~/ika_r18_runs/diagw`, `develop` `4d14d45`, 08:32–08:46, karar yok). `ridge` ×2 ve `benches` ×2 koşuldu, dördü de düştü. Koşu başına RPP 130–191 kez "collision ahead" verdi, 26–43 kez sabır aşıldı; `EscapeBackUp` arkada ölümcül hücre buldu.

- **`ridge`:** araç sırt üstünde, önünde ve çevresinde dağınık engel bandı hücreleri var. Bunlar 12–24°'lik eğimde ve gözlenen en alçak nokta zeminle aynı yükseklikte (taş değil). NAT_027'nin hedeflediği düzlem sapması bu.
- Aynı son dökümlerde çevrimdışı (`crest_near3.py`), aracın 2 m çevresindeki taştan uzak engel: koşu 1 22 → 5, koşu 2 8 → 0 (aday). Taş yakalama bu koşularda değişmedi.
- **`benches`:** aday değişiklik getirmiyor (2 m çevresi 10 → 10, 8 → 7). Araç gerçek basamak kenarlarında (`step`, `shadow`) takılıyor; bu ayrı bir sorun.
- Yatma raporu simülasyonda ilk kez çalıştı. Örnek: `benches` 2'de 24.6° (eğim 15.3°, yamaca göre 21°, en yakın taş 1.43 m). Durdurma eşiği aşılmadı.

### Veri öncesi ek (2026-12-16 09:10; koşu başlamadı, ölçütler değişmez)

- EXP_NET_002 `develop`'a girdi (`22828f1`). Ön kayıttaki kurala göre aday yeni `develop` üstüne taşındı: `feature/nav-plane-max-quadric-r2` `e2d877b` (`59f8b50` üstüne aynı iki commit). `ros2_ws` farkı `7502589` ile aynı; `rover_navigation` testleri 95/95. `nat027/CANDIDATE` = `e2d877b`.

## Sonuç (2026-12-16 18:20) — **ALINMADI** (B1 8/10)

Koşu `e2d877b`, 13:07:41–18:18:59, `~/ika_r18_runs/nat027`. LOC_010 koşu başladıktan sonra `develop`'a girdi; aday taşınmadı.

| Ölçüt | Sonuç | Karar |
|---|---|---|
| B1 `slopes` ×10 ≥ 9/10 | **8/10** | **düştü** |
| B2 `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar` ×5 | hepsi 5/5 | geçti |
| B2 `hazard_approach` ×5 ≥ 4/5 | 4/5 (koşu: `s_south_of_pit` durum 6) | geçti |
| B3 `survey` ×3 ≥ 2/3, küçük kutu daralması yok | 3/3, daralma 0 | geçti |
| B4 `ditch` zarf ≥ 2/3 | 3/3 | geçti |
| B5 `colorized_points`, `navigation`, `hazard` | 3/3 | geçti |
| B6 `ramp_over` ×2 | 2/2 | geçti |

A (taş, yatma) ve W (üçüncü dünya) ön kayda göre koşulmadı.

- **Hedef tuttu:** v0.6'yı düşüren rampa tepesi hatası (`c_25deg_top` ya da `a_15deg_top` durum 6) 10 `slopes` koşusunun hiçbirinde yok. v0.6 s1'de 10'da 2'ydi.
- **Düşüş başka bir yerde:** iki koşuda `e_30deg_top` (çıkılamayan 30° blok, hedef blok ortası (23.23, 12.0)) durum 6 ile, ama sınırın ötesinde bitti.
  - Koşu 4: (19.78, 15.15), hedefe 4.68 m. Koşu 8: (26.97, 15.19), 4.91 m. Sınır 4.5 m.
  - İki nokta da 30° blok ile 35° blok arasındaki 3 m'lik koridorun **girişleri** (blok köşeleri). Başarılı koşular koridorun ortasında (y ≈ 15.7, 3.7–4.0 m) ya da blok yanlarında bitiyor.
  - Bu iki koşu en kısa sürenler arasında: 88 s ve 90 s (diğerleri 91–156 s). RPP "collision ahead" ardından hedef iptal.
  - Önceki 45 `e_30` koşusunda (v0.6, NAT_022–026) köşe bitişi yok. Adayla ilgili olabilir; kanıt yok.
- **Tasarım iddiası düzeltmesi:** ön kayıtta aday için "bugünkü düzlemin vermediği engeli üretemez" dendi. Bu tam doğru değil:
  - Bant `[band_ground + low, band_ground + 1.2 m)` aralığında sayılıyor. Zemin yükselince, eskiden 1.2 m tavanın üstünde kalan dönüşler banda girebilir.
  - Bant zemini hâlâ `ground`'ı aşamaz, yani etki yalnız 1.2 m'den yüksek yapıların dibinde olabilir. Bu deneydeki bloklar 1.0 m; sınırlayıcı etki beklenmez ama dışlanmadı.
- **Karar:** aday `develop`'a girmez. Sürüm (EXP_RELEASE_009) ön kaydı yapılmadı.
- Devamı: tanı `diag30` (yalnız tanı; aday ile `slopes` ×6, harita katmanları her yayında kaydedilir; SURV013'ten sonra kuyrukta). Köşe bitişi adaydan geliyorsa düzeltilmiş bir aday (NAT_028) ön kaydedilir.
