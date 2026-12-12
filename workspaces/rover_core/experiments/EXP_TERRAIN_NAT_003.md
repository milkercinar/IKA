# EXP_TERRAIN_NAT_003: hücre sütunu adayı, hata türüne göre ölçüm + eski parkur gerilemesi

## Deney Başlığı

EXP_TERRAIN_NAT_002 aşama 1 düştü. Ama hiçbir düşüş adayın hedeflediği hatadan (başlangıçtan > 5 m yukarıdaki zeminin gölge olması) gelmedi. Bu deney adayın etkisini tekrar sayısıyla ve hata türüne göre ölçer, eski parkurlarda gerilemeye bakar.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-cell-column`, bu commit. Kod NAT_002 ile aynı (`cell_column: true`).
- Testte yalnız tanı satırları eklendi: GLIM global ile odometri farkı, IMU tepe değerleri, 5 s rapor. Eşikler aynı.

**Aşama A (doğal arazi, harita katman dökümüyle):**
- Koşular: `hills` ×3, `mountain` ×3, `gullies` ×2, `rocky` ×2.
- A1: `hills` + `mountain` 6 koşuda a_summit `SUCCEEDED` (≤ 0,6 m) **≥ 3/6**. Aynı kodun eski hali bu iki arazide 0/3 (NAT_001 iki koşu + tanı koşusu).
- A2: 10 koşunun hiçbirinde takılma ya da düşüş, başlangıçtan > 5 m yukarıda biriken gölgeden olmaz. Karar `lethal_why.py` ile takılma anındaki dökümden verilir.
- Bilgi: her düşüşün türü (devrilme durması, GLIM sıçraması, gerçek dik ya da kaya engeli, diğer), en büyük eğim, konum hatası.

**Aşama B (eski parkurlar, gerileme yok):** NAT_002 aşama 2 ile aynı.
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- `test_sim_survey` ×1.

**Karar:**
- A1, A2 ve B geçerse aday `develop`'a girer.
- Biri düşerse girmez.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `IKA-wt-r12`.

## Sonuç

(koşudan sonra)
