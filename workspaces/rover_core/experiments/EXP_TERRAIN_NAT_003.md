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

## Sonuç (2026-12-13; A 20:59–00:01, B 00:01–03:27) — **alındı** (`develop` `dd0cc9d`)

Kayıtlar `~/ika_r18_runs/nat003` (`run.log`, `a_*`, `b/runs.tsv`). Aday `b509183`.

**Aşama A (doğal arazi, 10 koşu):**

| Arazi | Zirve | Bütün test | Düşüşün türü |
|---|---|---|---|
| `hills` ×3 | 3/3 | 2/3 | 3. koşu: tek hatalı tarama (zeminden 12 m yukarıda) sütunları yanlış sabitledi; harita kapısı "görülmemiş zemin" |
| `mountain` ×3 | 3/3 | 0/3 | üçü de zirveye 1,3 m uzaklıktaki 0,18 m taşa oturma; 3. koşuda taştan kayıp 4,8 m aşağıda kaldı |
| `gullies` ×2 | 2/2 | 0/2 | geçiş hedefi yanında ağaç tacı altında zemini sütun dışında kalan hücreler (sahte engel); 2. koşu dönüşte dik vadi dudağı |
| `rocky` ×2 | 2/2 | 1/2 | 2. koşu: düz başlangıç alanında GLIM kayması (map→base 1,57 m) |

- **A1: zirve 6/6** (`hills` + `mountain`; eşik ≥ 3/6). Geçti.
- **A2:** hiçbir takılma başlangıçtan > 5 m yukarıdaki gölgeden değil. Geçti.

**Aşama B (eski parkurlar):**

| Test | Sonuç | Eşik |
|---|---|---|
| `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach` | her biri 5/5 | ≥ 4/5 |
| `ditch` ×3 | test çıkışı 0/3; zarf kuralıyla **3/3** (x−137 = 7,91 / 7,88 / 7,90; \|y−44\| = 0) | ≥ 2/3 |
| `test_sim_survey` | 1/1 | 1/1 |

**Karar:** A1, A2 ve B geçti. `cell_column` `develop`'a alındı (`dd0cc9d`, 2026-12-13 03:28). Kalan düşüş türleri için adaylar: NAT_004 (kendini onaran sütun) ve NAT_005 (harita çerçevesinde ilerleme). Taş eşiği, düz alanda GLIM ve 60 m harita sahibin kararını bekliyor.
