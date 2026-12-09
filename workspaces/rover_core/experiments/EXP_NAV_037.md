# EXP_NAV_037: Başlangıç kilidi — gölge kuralının "bakılan bölgesi" yalnız LiDAR'ın önünde

## Deney Başlığı

**Görülen:** araç ilk görevin başında, yerinde döndükten ve ~0.3 m ilerledikten sonra yanında beliren ölümcül hücreye takılıyor. Kurtarma dönüşleri de reddediliyor.
- Kapı kaydı: `mapped obstacle in the turning sweep at (−0.6…−0.9, −0.2…−0.6)` (harita = başlangıç pozu).
- Görüldüğü yerler: EXP_NAV_028 eğim 2, EXP_NAV_031 çukur 3, EXP_NAV_033 çukur 1 (kısmi), EXP_LOC_007 çukur 4 (kısmi), EXP_LOC_008 çukur 2.
- İki farklı dünyada aynı harita noktasında; yani dünyadaki bir şey değil, başlangıç pozuna göre bir şey.
- EXP_NAV_025'ten (12-08 12:29; negatif tehlike payı araca yakın da uygulanıyor) önce 63 koşuda 0, sonra 48 koşuda 5.

**Teşhis (2026-12-09 19:25–20:35):**
- **Ölçüm testi:** `test_sim_start_probe` (dal `probe/start-lock` `d4b7ab7`, yalnız teşhis). Plato başlangıcı ve çukur testinin ilk hedefi.
  - 24 koşuda kilit yok (`~/ika_r18_runs/probe037`, `probe038`).
- **Katman kaydı:** `MAP_PROJECTION_DEBUG_DIR`, çukur testinin kendisinde (`probe039`). Koşu 2'de hücre yakalandı.
  - (−0.9, −0.5) bir **gölge**: hiç yansıma yok, "bakılan bölgede" 4 tarama, yanında araç seviyesinde zemin.
  - Çevresindeki üç hücre de negatif tehlike payı.
  - O an araç (0.03, −0.14), yön −96°. Hücre gövde koordinatında (0.46, −0.89): gövdenin sağ yanında.
- **LiDAR'ın gerçekten gördüğü:** araç başlangıçta dururken zemin yansıması gövdenin x 0.6–0.8 m önünden başlıyor (|y| ≤ 1.9 m), gerisi hiç yok (`probe038`, 6 koşu).
- **Sonuç:** gölge kuralının "bakılan bölgesi" `base_link` merkezli (1–4 m, ±60°). Kenarları gövdenin yanına, öne eğik LiDAR'ın takılma düzleminin gerisine taşıyor.
  - Araç başlangıçta yerinde dönünce, hiç görülmemiş bir yan hücre "bakıldı ama zemin yok" sayılıyor ve gölge (olası çukur) oluyor.
  - Yön tam −96° civarında kalınca oluyor; bu yüzden seyrek (~%5–10).

## Değişiklik

Dal `feature/start-lock-view` `5744927` = `origin/develop` `956fa37` + yalnız `rover_navigation`.
- `terrain_hazards.view_sector`: isteğe bağlı `min_forward`. Yalnız merkezi pozun önünde bu kadar ileride olan hücreler.
- `map_projection.py`: yeni `shadow_view_behind_sensor_m`. `< 0` ise kapalı, yani eski davranış.
  - `≥ 0` iken bakılan bölge = eski bölge ∩ (gövde x ≥ `lidar_link` x − değer). `lidar_link` x her taramada TF'den okunur, sayı kopyalanmaz.
  - Simülasyon ayarında 0.0.
- **Güvenlik:** çıkarılan hücreler LiDAR'ın göremediği hücreler. Oradaki "yansıma yok" bir çukur kanıtı değil.
  - Önde görülebilen bölgedeki gölge kuralı, basamak kuralı, negatif pay ve gölge belleği aynı.
  - Birim test: önde kalan bir düşüş hâlâ gölge.
- **Birim testler:** 3 yeni. Kilit hücresi eski kuralla birebir (−0.9, −0.5) çıkıyor, yeni kuralla çıkmıyor. `rover_navigation` 61/61.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**Standart regresyon** (EXP_LOC_006 / EXP_NAV_033 listesi ve eşikleri, değişmeden):
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0; `c_below_cliff` en az 2/5.
- `test_sim_terrain_slopes` ×5 ≥ 4/5; `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3; `test_sim_localization` ×3 3/3.
- Tekler geçer: `survey_localization`, `mapping`, `navigation`, `terrain_rough`, `terrain_slippery`, `terrain_ditch` (sapma kuralıyla), `smoke`, `colorized_points`.

**Başlangıç kilidi:**
- **K1:** çukur ×5, eğim ×5 ve `test_sim_start_probe` ×20 (30 başlangıç) içinde, ilk görevde başlangıç pozunun 1.5 m yakınında kapının dönüş reddi (`mapped obstacle in the turning sweep at (x, y)`, |x|, |y| < 1.5) 0 olmalı.
- **K2:** aynı 30 başlangıcın katman kaydında, ilk 60 s içinde başlangıcın 1.3 m yakınında ölümcül hücre 0 olmalı.
  - Çukur, eğim ve ölçüm koşuları `MAP_PROJECTION_DEBUG_DIR` ile, her koşu ayrı klasörde.
- **K3:** ölçüm koşularında araç 60 s'de ≥ 5 m ilerler (20/20).

**Karar:**
- Hepsi geçerse aday `develop`'a alınır: dosyalar `5744927` ile aynı.
- Biri düşerse alınmaz; neden kayda geçer.
- K1/K2 tek başına zayıf kanıttır, çünkü kilit `develop`'ta da seyrek. Mekanizma kanıtı birim testtedir. Bu ölçütler "zarar yok, kilit görülmedi" içindir.

## Ortam

Zincir `~/ika_r18_runs/nav037/chain.sh 5744927`, `IKA-wt-lock`. Bir anda tek Gazebo. Ölçüm testi aynı ağaçta izlenmeyen dosya olarak durur, commit edilmez.

## Sonuç (2026-12-09, çukur ×5 20:23–21:06, eğim ×5 21:06–21:43, dağ ×5 21:43–21:59; erken durduruldu) — **alınmadı**

Kayıtlar `~/ika_r18_runs/nav037` (`reg_*`, `reg`, `layers/`). Aday `5744927`.

| Ölçüt | Sonuç | Eşik |
|---|---|---|
| çukur ×5 | **5/5**; çukur en az 0.93 m, hendek en az 0.84 m, düşme 0, iz 0; `c_below_cliff` 5/5 | 5/5; 0.92 / 0.81; ≥ 2/5 |
| eğim ×5 | **5/5** | ≥ 4/5 |
| dağ ×5 | **3/5** | ≥ 4/5 |
| K1 (çukur + eğim, 10 başlangıç) | başlangıçta dönüş reddi 0 | 0 |

**Dağ koşuları:**
- **Koşu 4:** iki hedef de `status 4`. Eve dönüşte araç gerçek hedefe 0.61 m uzaklıkta kaldı; sınır 0.60. Zirvede bir "önde engel" olayı ve 82 s; `develop`'ta 76–90 s ve olay yok.
- **Koşu 5:** zirve `status 6`. Araç bir yan yamaçta kaldı: yuvarlanma −20° (eğim uyarısı ×6), "mapped hazard ahead" ×2, `spin` ve `backup` sonuçsuz. z 1.72 m, hedefe 5.64 m.
- `develop`'un son 15 dağ koşusunda (EXP_NAV_030, EXP_NAV_033, EXP_LOC_006) zirve 15/15. Yan yamaç uyarısı ya da "önde engel" hiç yok.
- **Yorum:** LiDAR'ın göremediği yan hücrelerin gölge sayılması yalnız başlangıcı kilitlemiyormuş. Dağda aracı aşağı tarafı görünmeyen yamaçlardan da uzak tutuyormuş. Kural her yerde kalkınca rota değişti.

**Karar:**
- Ön kayıt gereği aday alınmadı.
- Dağ 3/5 ile sonuç artık değişemeyeceği için kalan liste ve 20 ölçüm koşusu koşulmadı (erken durdurma; ön kayıtta yazılı değildi, burada not edilir).
- Mekanizma bulgusu (gölge, sensörün arkasında) geçerli. Daha dar bir aday EXP_NAV_039: kural yalnız başlangıç pozunun 1.5 m yakınında.
