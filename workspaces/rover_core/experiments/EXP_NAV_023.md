# EXP_NAV_023: Yalnız negatif tehlikelerin (çukur, hendek, uçurum) çevresine ek pay (aday)

## Deney Başlığı

EXP_NAV_022 bulgusu: çukurda eşik altı yakın geçişler yandan oluyor. Ölümcül sınır gerçek kenarın en az ~0.5 m dışında, gövde yarı genişliği 0.386 m; toplamda `base_link` kenardan ≈ 0.9 m'de kalıyor (sahibin kuralı ≥ 0.92 m).

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08.
- Dayanak: sahip kararı, 2026-12-08 ~07:30. Soru: "Çukur payı ... Ne yapalım?" Seçilen: "Yalnız çukur kenarına pay (Önerilen)". Açıklama: "Haritada yalnız çukur, hendek ve uçurum gibi düşme tehlikelerinin çevresi ~15 cm genişletilir. Kayalar ve iki kaya arasından geçiş etkilenmez. Ön kayıt ve tam regresyonla denerim; geçerse develop'a girer."
- Mod: `SIMULATION_ONLY`.
- Kontrat değişmez: aynı konu ve çerçeveler; yalnız `map_projection` iç parametresi `negative_hazard_margin_m`.
- Güvenlik zinciri sıkılaşır, gevşemez.

## Değişiklik (`feature/nav-negative-margin`, `develop` `40f2b2e` üzerine)

`terrain_hazards.negative_margin()`:
- **Tohum:** zemini aracın zemininden `max_step_m` (0.2 m) fazla aşağıda olan basamak hücreleri, bunların yanındaki kenar hücreleri ve yakın görüş gölgeleri.
- **Ek ölümcül pay:** tohumdan `negative_hazard_margin_m` içindeki hücreler.
- **Pay büyüklüğü:** 0.2 m. Hücre boyu 0.2 m olduğu için sahibe söylenen ~15 cm yerine bir hücre.
- **Hariç:** aracın geçtiği hücreler (`driven`). Aracın altındaki hücreler eskisi gibi `clear_own_footprint_margin_m` ile serbest kalır.
- **Duvar ve kutular pay almaz:** alt yanları aracın zemin seviyesinde.
- `negative_hazard_margin_m: 0` eski davranıştır.

**Birim testleri** (`rover_navigation` 54/54):
- çukurun araç tarafında tam bir hücre ek pay;
- kutunun çevresinde yok;
- gölgede pay;
- 0 iken hiç yok.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-08 07:45; sonra değişmez)

**Hipotez:** yandan çukur payı en az bir hücre (~0.2 m) artar; başka testlerde gerileme olmaz.

**Liste ve eşikler EXP_LOC_003/005 ve EXP_NAV_021 ile aynı:**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0.
- `test_sim_terrain_slopes` ×5 ≥ 4/5.
- `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- `test_sim_localization` ×3 3/3.
- Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_smoke`, `test_sim_colorized_points`.
- `test_sim_terrain_ditch` ×1: EXP_LOC_003 sapma kuralı. `a_lane_end` `status 6` (7.8, 0–0.45) çevresinde düşerse gerileme değildir.
  - Not: dar oluk (0.3 m) bir negatif tehlikedir, pay alabilir. Hendek şeridi başka bir noktada ya da sebeple düşerse gerilemedir.

**Ek bilgi (eşik değil):**
- Çukur ×5'te en kısa mesafeler EXP_NAV_022/LOC_005 ile karşılaştırılır.
- `develop`'ta iki engel arasından geçişi doğrudan sınayan bir simülasyon testi yok. Kutu ve sütun yakınını `survey_lidar` ve `survey_localization` ölçer; "kutuya pay yok" iddiası birim testindedir.

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz.

## Ortam

- Zincir `~/ika_r18_runs/nav023/chain21.sh`, `IKA-wt-pits`. Bir anda tek Gazebo.

## Ek karar kuralı (2026-12-08 08:00; çukur koşusu 3 bitmişti ama `c_below_cliff` sonucuna bakılmadı)

Çukur koşuları 1–2'de mesafeler eşiğin üstündeydi (1.11/1.14, 1.03/1.11 m), ama `c_below_cliff` iki koşuda da `status 6` ile düştü.
- **Sebep (koşu 1 günlüğü):** `d_in_pit`'ten sonra araç çukurun yanında duruyor. Nav2 `spin` "Collision Ahead" ile çıkıyor, `backup` hemen düşüyor: pay hücreleri yerel maliyet haritasında (trinary) ölümcül ve aracın dönme dairesinde.
- **`develop` tabanı:** `c_below_cliff` son `develop` eşdeğeri serilerde 17/26 başarılı (`loc003`, `loc005`, `nav020`, `nav021`, `nav022`, `color017`).
- Test vazgeçmeye izin veriyor (`succeed_or_give_up`), bu yüzden ön kayıttaki eşikler bu yetenek kaybını yakalamıyor. Bu eksik ön kayıtta görülmedi.

**Kural (ön kayda ek, sıkılaştırır):**
- Çukur ×5'te `c_below_cliff` 5'te 2'den az başarılıysa aday ön kayıt eşiklerini geçse bile alınmaz.
  - `develop` oranı 0.65 iken 2/5'in altına düşme olasılığı ~%5.
- Bu durumda kalan liste çukur ×5'ten sonra durdurulur ve simülasyon zamanı EXP_NAV_024'e verilir.
