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

(koşudan sonra)
