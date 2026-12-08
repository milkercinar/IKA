# EXP_NAV_027: Teşhis — dolgulu dönüşe rağmen dolgu kilidine nasıl giriliyor?

## Deney Başlığı

EXP_NAV_025 (dolgulu dönüş taraması) `develop`'ta `c_below_cliff` 5/5 verdi. Ama EXP_LOC_006 çukur koşuları 1–2'de `develop` davranışıyla (aday hiç devreye girmedi) `c_below_cliff` yine düştü:
- `backup` anında "Collision Ahead" ile düşüyor;
- RPP "detected collision ahead" diyor;
- kapı dönüşü kesiyor.

Dolgulu dönüş, kilide dönüşle girişi kapatıyor. Başka bir giriş yolu var.

**Hipotezler (doğrulanmadı):**
- **H1 (harita büyümesi):** araç dururken yakın görüş yeni basamak ya da gölge hücreleri ekliyor. 0.2 m pay bunların çevresine ekleniyor ve dolgulu izin içine düşüyor.
- **H2 (yandan ya da ileri yaklaşma):** RPP ve kapı aracı dolgunun içine sürüyor. Örneğin kapı ileri denetimi dolgusuz, ya da hücreler 0.2 m çözünürlükte ve Nav2 yerel haritası 0.05 m'de farklı örnekliyor.
- **H3 (konum kayması):** yayımlanan konum oynuyor; araç kımıldamadan izi hücrelere değiyor.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08.
- Dayanak: "tamamdır devam et" (~12:31).
- Mod: `SIMULATION_ONLY`.

## Ön kayıt (2026-12-08 12:41, koşulardan önce sabit)

- **Yalnız teşhis; aday yok, karar ölçütü yok.**
- **Kod:** `origin/develop` `0e83ee0` (EXP_NAV_025 içinde). Worktree `IKA-wt-pits`.
- **Koşular:** `test_sim_terrain_negative` ×5.
- **Kayıt (`ros2 bag record`):** `/mapping/traversability`, `/localization/pose`, `/cmd_vel`, `/sim/vehicle/cmd_vel`, `/sim/vehicle/odometry`, `/vehicle/status`, `/local_costmap/costmap`, `/local_costmap/published_footprint`.
  - Kayıt yükü zamanlamayı değiştirebilir; hiçbir ölçüte sayılmaz.

**Çıkarılacaklar:** her "backup failed" anında:
1. Dolgulu izin (0.1 m) içine giren ölümcül hücreler. `/mapping/traversability` ve `/local_costmap/costmap`'te ayrı ayrı.
2. Bu hücrelerin ne zaman ölümcül olduğu ve o sırada aracın hareketi:
   - araç dururken ortaya çıktıysa H1;
   - araç hareket ederken hücreye yaklaştıysa H2;
   - konum oynadıysa H3.
3. Hücrenin türü, mümkünse: basamak/gölge mi, pay mı. Pay, basamak/gölge hücresine ≤ 0.2 m uzaklıktaki ek hücredir; geriye dönük olarak yeniden hesaplanır.

Sonuca göre ayrı bir aday deneyi önceden kaydedilir.

## Ortam

- Zincir `~/ika_r18_runs/nav027/chain25.sh`, EXP_LOC_006 zinciri (`chain24`) bittikten sonra. Bir anda tek Gazebo.
