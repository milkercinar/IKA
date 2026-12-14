# EXP_TERRAIN_NAT_023: kurtarmada global harita temizliği yok (tek başına) — önce eski parkurlar

## Deney Başlığı

NAT_021/022 adayı iki değişiklik içeriyordu. A'da iyi sonuç verdi (22/30, kilitlenme 0), ama NAT_022 B'de `test_sim_survey` düştü: `pillar` "reverse_refused". Koddaki R16 notuna göre bunun nedeni muhtemelen geniş global engel paydı; 1,5 m pay daha önce de `pillar`'ı bozmuştu.

Bu deney ikinci değişikliği tek başına sınar: kurtarma turunda global harita temizlenmez. Böylece 3B haritanın sınırda kaçırdığı taşın 2B tarama işareti silinmez, geri çekilen araç aynı cebe yeniden girmez (`rocky`).

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip talimatı: "en iyiye getirene kadar durma ... onayımı da bekleme".
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:** `feature/nav-no-global-clear`, commit `5bf407f`. Bu, `develop` + yalnız davranış ağaçlarında kurtarma turundaki global harita temizliğinin kaldırılması. Planlama hatasındaki temizlik duruyor. Maliyet haritaları, engel payı ve survey ağacı değişmez.

**Ölçüm araçları:** `nat008/tools/live_eval.py`, `nat010/tools/columns.py`, `nat005/tools/a1_eval.py`, `nat005/tools/classify.py`. Kesik son dökümler atlanır.

**Aşama A (doğal arazi; aynı 10 koşu; B'den sonra):**
- A1 (gerileme yok): doğal hedef `SUCCEEDED` **≥ 19/30** (`develop`/NAT_017: 21/30; NAT_021: 22/30; `develop` NAT_003–006 ortancası 18).
- A2: zirve **≥ 5/6**.
- A6: hiçbir koşuda ≥ 120 s sessiz takılma yok.
- A7: kıpırdamadan düşen hedef **≤ 2** (NAT_017: 3, NAT_021: 0).
- Bilgi: `gullies` hedefleri (gölge kuralı nedeniyle bu adayın ölçütü değil), düşüş türleri.

**Aşama W:** koşulmaz.

**Aşama B (eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_ramp_over` ×2: **2/2**.
- `test_sim_nav_escape` ×2: bilgi (`develop`'ta 0/2).

**Karar:**
- B ve A geçerse aday `develop`'a girer.
- B'den biri düşerse A koşulmaz ve aday girmez.
- `ditch` yalnız zarf kuralıyla sayılır.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat023/run.sh` (A, W, B sırasıyla).

**Sıra:** NAT_022 durdurulduktan sonra otomatik (`nat023/chain.sh`); B önce, sonra A.

## Sonuç

**Karar: aday (`5bf407f`) `develop`'a girmez. B'de ölçüt düştü, A koşulmadı.** Koşu 2026-12-15 01:23:34'te elle durduruldu.

Aşama B (2026-12-14 21:56 – 2026-12-15 01:22):
- 5/5 geçti: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch`: zarf kuralıyla 2/3 geçti. Koşu 1'de x−137 = 7,80; koşu 2'de 6,98 (FAIL); koşu 3'te 7,77.
- `test_sim_survey`: **düştü** (1548 s). `test_5_pillar_completed` testi `reverse_refused` verdi. Günlükte şu satır var: "back-out 0.15 m refused … heading −8.9 deg off the probe line". Bu, `develop`'ta da görülen kısa geri çıkış hatasıdır (v0.5'te 28 koşuda 3 kez). Adayın değiştirdiği davranış ağacıyla bağı görünmüyor; düzeltmesi EXP_SURVEY_009'da sınanıyor.
- Ön kayda göre bu bir ölçüt düşüşüdür. Altyapı hatası değildir, ikinci deneme hakkı doğmaz. Bu yüzden `colorized_points`, `navigation`, `hazard`, `ramp_over` ve `nav_escape` koşulmadı.

**Sonraki adım:** EXP_SURVEY_009 geçip survey düzeltmesi `develop`'a girerse, aday yeni bir ön kayıtla yeniden sınanabilir. Bu deneyin eşikleri değişmez.
