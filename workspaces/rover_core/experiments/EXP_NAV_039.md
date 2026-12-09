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

## Sonuç (2026-12-09, çukur koşu 1–2, 22:03–22:19, erken durduruldu) — **alınmadı**

Kayıtlar `~/ika_r18_runs/nav039`. Aday `6bbe200`.

| Koşu | Sonuç | Çukur / hendek (m) | `c_below_cliff` |
|---|---|---|---|
| 1 | geçti | 1.15 / 0.98, düşme 0, iz 0 | `status 4`, hedefe 0.43 m |
| 2 | **düştü** | 1.49 / 1.27, düşme 0, iz 0 | `status 4` ama hedefe **0.64 m** (sınır 0.6) |

**Koşu 2 neden düştü:**
- Bütün seyir denetimleri geçti; çukur ve hendek eşikleri geçti.
- `c_below_cliff` başarılı bitti, ama araç rampadan indikten sonra konum hatası 0.45 m'ydi: (+0.33, −0.30). Bu yüzden gerçek dünyada hedefe 0.64 m kaldı.
- Geçmiş kayıtlarda `c_below_cliff` başarılı bitişte hedef uzaklığı 129 koşuda: ortanca 0.29, p90 0.46, en büyük 0.56 m. Konum hatası 219 kayıtta: ortanca 0.12, p95 0.30, en büyük 0.45 m (bu koşu). 0.6 m'nin aşılması ilk kez.
- Adayın dokunduğu yer değil: kural yalnız başlangıcın 1.5 m yakınında gölge hesabını değiştirir; hata 20 m ötede, rampa inişinde konumlamadan.
- Başlangıç kilidi: 2 başlangıçta dönüş reddi 0, başlangıç yakınında ölümcül hücre 0.

**Karar:** ön kayıt gereği aday alınmadı. Kalan liste koşulmadı (erken durdurma). Sonraki adım EXP_NAV_040.
