# EXP_NAV_024: Negatif tehlike payı, aracın dönme dairesi dışında (aday)

## Deney Başlığı

EXP_NAV_023'ün devamı. Çukur, hendek ve uçurum çevresine 0.2 m ek ölümcül pay yandan geçiş mesafesini açtı (çukur koşuları 1–2: 1.11/1.14 ve 1.03/1.11 m). Ama `c_below_cliff` iki koşuda da düştü. `d_in_pit`'ten sonra çukur yanında duran aracın dönme dairesine pay hücreleri giriyor; Nav2 `spin` "Collision Ahead" ile çıkıyor, `backup` hemen düşüyor.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08.
- Dayanak: sahibin çukur payı kararı ("Yalnız çukur kenarına pay", ~07:30) ve "tamam durmadan devam et, benden haber bekleme" (07:46).
- Mod: `SIMULATION_ONLY`.
- Kontrat değişmez. Yalnız `map_projection` iç parametresi.
- Güvenlik zinciri gevşemez. Basamak ve gölge hücreleri her mesafede ölümcül kalır (`develop` ile aynı). Yalnız EXP_NAV_023'ün eklediği pay, aracın yakınında eklenmez.

## Değişiklik (`feature/nav-negative-margin-release`, EXP_NAV_023 adayı `fe560bf` üzerine)

- `negative_hazard_margin_release_m: 1.0`: `base_link`'e 1.0 m'den yakın hücrelere pay eklenmez.
  - 1.0 m = dönme dairesi: dış çevre yarıçapı 0.873 m + Nav2 iz dolgusu 0.1 m.
- `negative_hazard_margin_m: 0.2` aynı.
- 0 iken EXP_NAV_023 davranışıdır.

**Bırakılan seçenek (koşulmadı):** pay hücrelerine 100 yerine 99 maliyet.
- Yerel harita trinary olduğu için 99 serbest olurdu.
- Ama global haritada pay hücreleri ölümcül hücreye 0.2 m'den yakın, yani zaten iç yarıçap şişirmesinin (~0.49 m, maliyet 253) içinde. 99 (~251) planı değiştirmezdi, etkisi `develop` ile aynı olurdu.

**Beklenen ödünleşim:** araç çukura yandan yaklaşırken yakınındaki pay kalkar. Yerel kontrolcü ve kapı `develop` sınırını görür. Global yol ve RPP'nin baktığı ileri nokta (0.5–1.5 m) payı hâlâ görür. Yandan mesafe kazancının bir kısmı kaybolabilir; bu deney bunu ölçer.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-08 08:01; sonra değişmez)

**Hipotez:** yandan çukur payı korunur ve `c_below_cliff` yeteneği `develop` düzeyine döner.

**Liste ve eşikler EXP_NAV_023 ile aynı:**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0.
  - **Ek (EXP_NAV_023 ek kuralı):** `c_below_cliff` en az 2/5 başarılı.
- `test_sim_terrain_slopes` ×5 ≥ 4/5.
- `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- `test_sim_localization` ×3 3/3.
- Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_smoke`, `test_sim_colorized_points`.
- `test_sim_terrain_ditch` ×1: EXP_LOC_003 sapma kuralı. `a_lane_end` `status 6` (7.8, 0–0.45) çevresinde düşerse gerileme değildir.

**Erken durdurma:** çukur ×5'te bir eşik düşerse kalan liste durdurulur. Aday sonucu değişmez; durdurma kaydedilir.

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz.

## Ortam

- Zincir `~/ika_r18_runs/nav024/chain22.sh`, `IKA-wt-surv`. EXP_NAV_023 zinciri (`chain21`) bittikten ya da durduktan sonra başlar. Bir anda tek Gazebo.
