# EXP_NAV_009: Dar geçit, aday P8 (harita inceltmesi + global 0.1 m + Smac 2D)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05: "iki cismin arasından geçemiyor. Bunun geliştirilmesi lazım" ve "Dar geçit düzeltmelerine devam et".

EXP_NAV_008 (dal `feature/nav-gaps-p3`) sonuçları:

- P3 (harita engel inceltmesi): 3/7.
- Güvenlik zincirine dokunmayan pilotlar:
  - P5 (global 0.1 m): 1/4;
  - P6 (yumuşak şişirme): 1/4;
  - P7 (Nav2 simülasyonu kapalı): 0/6.
- Kök neden (P3 w150 koşu 3, P6 w150):
  - NavFn dar koridorda "Failed to create a plan from potential when a legal potential was found" ile yol üretemiyor;
  - `develop` haritası 0.2 m: duvarlar her yanda 0.2 m'ye kadar içeri yuvarlanıyor.

Pilotlar (2026-12-05 14:55–15:33, sayılmaz):

| Aday | İçerik | Dal / commit | w150 | o150 | w130 | w120 |
|---|---|---|---|---|---|---|
| P8 | P5 + Smac 2D | `feature/nav-gaps-p8` `c29a4cc` | 2/2 | 1/1 | 0/2 | 0/1 |
| P9 | P8, P3 haritası olmadan | `feature/nav-gaps-p9` `7de31e6` | 0/2 | 0/1 | 0/2 | 0/1 |

P9'un sonucu harita inceltmesinin şart olduğunu gösteriyor. P8'in 1.3 / 1.2 m düşüşleri girişte:

- RPP "collision ahead";
- araç kapısı "mapped hazard ahead at (5.7, 0.6)";
- yani güvenlik zarfı.

**Güvenlik zinciri notu:** P3 araç kapısının okuduğu haritayı değiştiriyor. Bu yüzden P8, sonuç ne olursa olsun Oğuzhan'ın onayı (ya da ADR) olmadan `develop`'a girmez.

Yalnız simülasyon. Geçit genişlikleri yer tutucudur; bir araç kabiliyeti iddiası değildir.

## Hipotez (koşudan önce sabitlendi, 2026-12-05 ~15:40; sonra değişmez)

Aday: **P8** (`feature/nav-gaps-p8` `c29a4cc`).

1. **Geçiş:** `test_sim_terrain_gaps` w150 ×4, w180 ×2, o150 ×3 (toplam 9).
   - Bir koşu iki yönde de `SUCCEEDED` ve hedefe ≤ 0.6 m ise geçer.
   - Ölçüt: **≥ 8/9** ve **bütün koşularda duvar teması 0**.
2. **Gerileme (P8 ×1, hepsi `PASSED`).** Smac planlayıcısı bütün `GridBased` hedeflerini değiştirdiği için tam liste:
   - `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_ditch`;
   - `test_sim_mapping`, `test_sim_survey_lidar`, `test_sim_survey`;
   - `test_sim_navigation`, `test_sim_nav_escape`;
   - `test_sim_terrain_plain`, `test_sim_terrain_rough`, `test_sim_terrain_grass`.
3. **Negatif engel.** P8 ×2 ve aynı zincirde `develop` ×1:
   - P8'in iki koşusu da `PASSED`;
   - gövde izi çukur/hendekte 0;
   - her tehlikede en yakın mesafe ≥ `develop` koşusunun değeri − 0.10 m.
4. **Yerel denetimler:** `rover_navigation` birim testleri (`test_map_projection_refine` dahil) ve 6 doğrulayıcı.

**Yalnız yazılanlar (eşik yok):** w130 ×2, w120 ×1.

**Karar kuralı:**

- 1–4 geçerse P8 "simülasyonda doğrulandı" olur. Oğuzhan'a onaya sunulur (P3 harita değişikliği güvenlik zinciri).
- Biri düşerse benimsenmez; sonuç kaydedilir.

## Ortam

- Experiment ID: EXP_NAV_009
- Tarih: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/nav-gaps-p8` (ön kayıt bu dosyanın ilk commit'i; aday kod `c29a4cc`).
- Koşu: yerel Humble, `IKA-wt-r12` derlemesi, `run_sim_repeats.sh`. Zincir `~/ika_r18_runs/night/chain60.sh` (chain59'dan sonra). Çıktı `~/ika_r18_runs/nav009/`.
- Fiziksel donanım: yok.

## Sonuç

Koşu: 2026-12-05 15:43–17:44, zincir `chain60`, çıktı `~/ika_r18_runs/nav009/`. Aday derlemesi `7abbeba` (kod `c29a4cc` ile aynı), karşılaştırma `develop` `e2247fa`.

**Karar: P8 benimsenmedi.** Ölçüt 1 ve 2 düştü; 3 ve 4 geçti. Eşikler ve koşu sayısı ön kayıttaki gibi kaldı.

| Ölçüt | Sonuç | Durum |
|---|---|---|
| 1. Geçiş ≥ 8/9, duvar teması 0 | **7/9** (w150 3/4, w180 2/2, o150 2/3); temas 0 | DÜŞTÜ |
| 2. 11 gerileme `PASSED` | **8/11** (ditch, mapping, survey düştü) | DÜŞTÜ |
| 3. Negatif engel | P8 ×2 `PASSED`, iz 0; çukur 1.00 / 0.97, hendek 1.03 / 0.95 ≥ `develop` (1.06 / 1.02) − 0.10 | GEÇTİ |
| 4. Birim + doğrulayıcı | `rover_navigation` 60/60; 6/6 doğrulayıcı | GEÇTİ |

Not: zincirdeki `negcheck.py` sabit 1.0 m eşiğiyle P8 #2 için "violation" yazdı. Ön kayıtlı ölçüt `develop` − 0.10 m olduğu için ölçüt 3 geçti sayıldı.

**Bilgi koşuları (eşik yok):** w130 1/2, w120 0/1. w120'de gidiş, girişte 7.45 m kala iptal; en yakın gövde açıklığı 0.508 m.

### Düşüşlerin nedenleri

1. **Geçit dönüşü (w150 #2, o150 #2, w130 #2).** Üçünde de gidiş başarılı (hedefe 0.32–0.35 m). Dönüş (`b_back`) geçidin ağzında (x ≈ 150) iptal oldu.
   - w150 #2 logu: RPP "detected collision ahead" 93 kez, "Controller patience exceeded" 17 kez, araç kapısı "mapped hazard ahead at (6.3, -0.6)" 2 kez, geri çekilme/`DriveOnHeading` zaman aşımı.
   - Duvar teması yok (en yakın 0.25–0.28 m).
   - Yorum: araç şerit sonunda döndükten sonra geçide eksenle hizasız yaklaşıyor. RPP'nin ileri çarpışma kontrolü ve araç kapısı (güvenlik zarfı) durduruyor. Gidişte araç zaten hizalı geldiği için sorun yok.
   - o150 #2'de kapanışta `collision_monitor` sonradan çöktü (exit −11). Test bittikten sonra olduğu için sonuca etkisi yok.
2. **`test_sim_mapping` (sözleşme bulgusu).** `test_5_projection_grids_contract`: `map` ve `traversability` ızgaralarının `info`'su eşit olmalı. P3, traversability'yi 0.1 m / 600×600 yapıyor; `map` 0.2 m / 300×300 kalıyor. `test_6` aynı nedenle hata verdi.
   - **P3 bu haliyle iki ızgaranın ortak geometrisini bozuyor.** İnceltme ancak iki ızgara birlikte değişirse (ya da bir ADR ile) mümkün.
3. **`test_sim_terrain_ditch`.** Gidiş iptal: Smac (`GridBased`) "failed to generate a valid path to (19.08, 0.00)" 14 kez; RPP "collision ahead" 158 kez; hendek hücrelerinin 0.273'ü ölümcül.
   - İnce haritada hendek geçişi kapanıyor gibi görünüyor. `develop` aynı testi geçiyordu (EXP_TERRAIN_012 serisi).
   - Konum hatası 0.71 m, takılmadan sonra büyüdü. Neden değil, sonuç olarak değerlendirildi.
4. **`test_sim_survey`.** `test_6_box_small_completed`: "hole_reverse_refused 1". Araç kapısı küçük kutudaki bir delik sondasında geri gitmeyi reddetti. Diğer 5 alt test tamamlandı. Tek koşu; Smac yolunun kutuya daha yakın geçmesiyle ilgili olabilir, gösterilmedi.

### Sonraki adaylar (yeni ön kayıt gerekir)

- **Dönüş hizalaması (güvenlik zincirine dokunmaz):** geçit ağzından önce eksene hizalı bir ara hedef (yaklaşma pozu). Görev/rota katmanında, RPP ve araç kapısı aynı kalır. Gidiş zaten böyle geçiyor.
- **Izgara geometrisi:** P3'ün `map` + `traversability` ikisini birlikte inceltmesi ya da yalnız global costmap tarafında inceltme. Hendek düşüşünü önlemek için hendek/negatif engel sınıfı inceltmeden hariç tutulmalı. Her durumda harita değişikliği = Oğuzhan onayı / ADR.
- 1.5 m altı (w130/w120) yine güvenlik zarfıyla sınırlı (dolgu 0.1 m + araç kapısı): sahibin kararı.

### Ek (2026-12-05 akşam, EXP_NAV_011 bulgusu)

Yukarıda 3. maddede "`develop` aynı testi geçiyordu" yazdık. Bu yanlış: `develop` `53d1527` de `test_sim_terrain_ditch`'te aynı noktada düşüyor (x ≈ 144.9, güverte; hendek köprüsü `develop`'ta kapalı).

- Bu test, ön kayıttaki gerileme listesine `develop` taban koşusu yapılmadan girmişti. Bu bir ön kayıt hatası.
- Hendek düşüşü P8'e yüklenemez. Karar yine değişmez: ölçüt 1 (7/9) ve `test_sim_mapping` / `test_sim_survey` düşüşleri yeterli.
- EXP_NAV_011'den itibaren gerileme listesindeki her düşüş için aynı zincirde `develop` koşusu yapılıyor.
