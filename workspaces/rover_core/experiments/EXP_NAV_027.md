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

## Sonuç (2026-12-08 15:09)

`develop` `e9b6128`, `~/ika_r18_runs/nav027` (14:32–15:07), kayıt `nav027/bag`. Çözümleme betikleri `nav027/ana/{trap.py,source.py}`.

**Koşular:** çukur ×5 geçti.
- Çukur 0.93 / 1.09 / 1.15 / 1.07 / 1.01 m; hendek 1.12 / 1.25 / 1.15 / 0.96 / 0.93 m.
- `c_below_cliff` 2/5 (koşu 3, 4).

**Düşüşlerin sebepleri farklı:**
1. **Koşu 1:** kapı dolgulu dönüşü kesiyor ("turning sweep at (3.2–3.8, −4.8)"). `spin` zaman aşımıyla düşüyor; `backup` iki kez tamamlandı; Nav2 61 s'de vazgeçti.
2. **Koşu 2:** araç çukurdan uzaklaştı. (13.5, −9.0) çevresinde, uçurum bölgesinde GridBased ve GridBasedApproach plan bulamadı. Kapı dönüşü kesiyor; vazgeçti (282 s).
3. **Koşu 5 (dolgu kilidi):**
   - Araç `d_in_pit`'ten sonra (3.62, −3.92)'de, yaw −85° ile burnu çukura dönük duruyordu.
   - Dönerken Nav2'nin dolgulu izi yerel haritadaki bir ölümcül hücreye değdi (mesafe 0.00).
   - O anda `/mapping/traversability`'de o noktada ölümcül hücre yoktu. Bir sonraki güncellemede (4.1, −4.9) eklendi; bu, çukur kenarının (y = −5) hemen üstündeki basamak hücresi.
   - Bundan sonra `backup` 5 kez anında düştü.
   - **H1 (harita büyümesi) bu koşu için destekleniyor:** kenar ancak yakından görülünce basamak olarak işaretleniyor. Araç oraya vardıktan sonra işaretlenen hücre, dolgulu izine değiyor.

**Toplu `c_below_cliff` (dolgulu kapı, `develop` eşdeğeri):** NAV_025 5/5, LOC_006 2/5, NAV_027 2/5 → 9/15. Eski `develop` 17/26. Dolgulu dönüş, kilidin dönüşle girişini kapattı, ama oran belirgin biçimde değişmedi. NAV_025'teki 5/5 büyük ölçüde şanstı.

**Yorum ve karar:**
- Tek bir düzeltme bu düşüşlerin hepsini çözmüyor. Test bu ayakta gerekçeli vazgeçmeye izin veriyor (`succeed_or_give_up`).
- **Değerlendirilen seçenek:** yaklaşma yolunu sondan kısaltmak (Nav2 `TruncatePath`, yalnız GridBasedApproach). Araç dönebileceği mesafede durur. Ama 30° rampa yaklaşmasını (3.7–4.2 m) sahibin onayladığı 4.5 m sınırına (`APPROACH_MAX_M`) iter. Koşulmadı.
- `c_below_cliff` için yeni aday şimdilik açılmadı. Ek kural (≥ 2/5) bütün adaylarda kalıyor.
