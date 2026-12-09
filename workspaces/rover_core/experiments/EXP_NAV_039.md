# EXP_NAV_039: Başlangıç kilidi — sensör düzlemi kuralı yalnız başlangıç pozunun yakınında

## Deney Başlığı

**Neden:** EXP_NAV_037 başlangıç kilidinin kaynağını buldu.
- Gölge kuralının "bakılan bölgesi" gövdenin yanına, öne eğik LiDAR'ın takılma düzleminin gerisine taşıyor.
- Araç başlangıçta yerinde dönünce, hiç görülmemiş bir yan hücre gölge oluyor.

**037 neden alınmadı:** kural her yerde uygulanınca dağ 3/5 oldu.
- Yan gölgeler aracı aşağı tarafı görünmeyen yamaçlardan uzak tutuyormuş. Kural kalkınca bir koşuda araç −20° yan yamaçta kaldı.
- Çukur 5/5 ve eğim 5/5 geçti; başlangıç kilidi görülmedi.

**Bu deney:** aynı kural, yalnız başlangıç pozunun 1.5 m yakınında.
- Orası aracın konulduğu, hiç görmediği zemin. Yerinde dönüş ~1.0 m süpürür.
- Başka her yerde bakılan bölge `develop` ile birebir aynı.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: sahibin ~19:23 onayı, "başlangıç kilidinden başla … defalarca test yap".
- Mod: `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

Dal `feature/start-lock-view-v2` `6bbe200` = 037 adayı `5744927` + yalnız `rover_navigation`.
- `view_sector(..., only_near=(x0, y0, r))`: `min_forward` yalnız (x0, y0)'a r içindeki hücrelere uygulanır.
- `map_projection.yaml`: `shadow_view_behind_sensor_m: 0.0` ve yeni `shadow_view_behind_sensor_start_radius_m: 1.5`. Merkez, haritanın başlangıç pozu.
- **Birim testler:**
  - Başlangıçta kilit hücresi çıkmaz.
  - Aynı dönüş 4 m ötede eski gölgeyi aynen verir.
  - `rover_navigation` 62/62.
- **Güvenlik:** önde görülebilen bölge ve başlangıçtan 1.5 m ötesi `develop` ile aynı. Yalnız başlangıçta, LiDAR'ın göremediği yan hücreler gölge sayılmaz.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

**Standart regresyon (EXP_NAV_037 ile aynı liste ve eşikler; sıra: çukur, dağ, eğim, gerisi):**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5.
- `test_sim_terrain_mountain` ×5 ≥ 4/5; `test_sim_terrain_slopes` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3; `test_sim_localization` ×3 3/3.
- Tekler geçer: `survey_localization`, `mapping`, `navigation`, `terrain_rough`, `terrain_slippery`, `terrain_ditch` (sapma kuralıyla), `smoke`, `colorized_points`.

**Başlangıç kilidi (037 ile aynı):**
- **K1:** çukur ×5, eğim ×5, `test_sim_start_probe` ×20 (30 başlangıç): ilk görevde başlangıcın 1.5 m yakınında dönüş reddi 0.
- **K2:** aynı 30 başlangıcın katman kaydında ilk 90 s'de başlangıcın 1.3 m yakınında ölümcül hücre 0.
- **K3:** ölçüm koşularında araç 60 s'de ≥ 5 m (20/20).

**Erken durdurma:** bir ölçütün tutması artık imkânsızsa kalan liste koşulmaz.

**Karar:**
- Hepsi geçerse aday `develop`'a alınır: dosyalar `6bbe200` ile aynı.
- Biri düşerse alınmaz.
- K1/K2 tek başına zayıf kanıt (kilit `develop`'ta da ~%5–10). Mekanizma kanıtı birim testlerde.

## Ortam

Zincir `~/ika_r18_runs/nav039/chain.sh 6bbe200`, `IKA-wt-lock`. Değerlendirme `eval_nav039.py` (037'ninkiyle aynı). Bir anda tek Gazebo.
