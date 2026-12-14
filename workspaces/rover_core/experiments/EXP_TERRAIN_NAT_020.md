# EXP_TERRAIN_NAT_020: gövde altı açıklığı 0,15 m — eski parkurlarda gerileme yok (B önce), doğal arazide taban

## Deney Başlığı

**Sahip kararı** (2026-12-14 ~08:58): "açıklığı 15 cm yap, devam et". Bu bir tasarım kararı; deney, onun mevcut yazılımla bir şeyi bozmadığını sınar.

NAT_018 (aynı aday) A'da 17/30 ve 5 kilitlenmeyle NAT_017'ün ölçütlerini geçemedi. Ama:
- doğal sonuçlar benzer kodla 17–22 arasında oynuyor;
- `hills` (açıklığın hedeflediği gövde oturması) 6/9 → 8/9 iyileşti.

Açıklık fiziği değiştirdiği için asıl risk eski parkurlardır (basamak, hendek, rampa, çukur). Bu yüzden önce B koşulur; ardından doğal arazide `develop` tabanının altına düşülmediği doğrulanır.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:** `feature/clearance-on-develop`, commit `d46bfe3`. Bu, `develop` (`887f97f` ile NAT_017 alınmış hali) + `feature/sim-clearance-15cm` `3cc0cd6`.
- Fark yalnız `config/simulation/sandbox_dimensions.yaml`: şasi `ground_clearance_m` 0,10 → 0,15, `height_m` 0,386 → 0,336; gövde üstü ve sensör yerleri aynı.
- `rover_description` testleri 17/17, doğrulayıcılar 6/6.

**Ölçüm araçları:** `nat008/tools/live_eval.py`, `nat010/tools/columns.py`, `nat005/tools/a1_eval.py`, `nat005/tools/classify.py`. Kesik son dökümler atlanır.

**Aşama A (doğal arazi; aynı 10 koşu, B'den sonra; gerileme yok):**
- A1: doğal hedef `SUCCEEDED` **≥ 16/30** (`develop` NAT_003–006'nın en düşüğü).
- A2: zirve **≥ 4/6** (`develop`'un NAT_005/006'daki en düşüğü).
- A6: hiçbir koşuda ≥ 120 s sessiz takılma yok.
- Bilgi: kilitlenme sayısı; taş yakalama; sütunlar; gövde oturması (gerçek konumla, taş üstünde takılma).

**Aşama W:** koşulmaz.

**Aşama B (eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_ramp_over` ×2: **2/2**.
- `test_sim_nav_escape` ×2: bilgi (`develop`'ta 0/2).

**Karar:**
- B ve A (A1, A2, A6) geçerse açıklık `develop`'a girer (`feature/sim-clearance-15cm` `3cc0cd6`, NAT_017'ün üzerine).
- B'den biri düşerse A koşulmaz ve açıklık girmez; düşen test incelenir.
- `ditch` yalnız zarf kuralıyla sayılır (`nat010/tools/ditch_envelope.sh`).
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat020/run.sh` (A, W, B sırasıyla).

**Sıra:** B önce, sonra A (koşu betiği `nat020/run.sh`).

## Sonuç

(koşudan sonra)
