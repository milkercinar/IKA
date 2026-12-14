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

**Karar: alınmadı** (2026-12-14 16:00). B'de `test_sim_survey` düştü; kural gereği A koşulmadı.

**Aşama B** (12:15–16:00):

| Test | Sonuç | Durum |
|---|---|---|
| `slopes` | 4/5 | geçti |
| `mountain` | 5/5 | geçti |
| `negative` | 5/5 | geçti |
| `rough` | 5/5 | geçti |
| `slippery` | 5/5 | geçti |
| `plain` | 5/5 | geçti |
| `mapping` | 5/5 | geçti |
| `survey_lidar` | 5/5 | geçti |
| `hazard_approach` | 5/5 (mesafe ihlali yok) | geçti |
| `ditch` | zarf kuralıyla 3/3 (x−137 = 7,33 / 7,35 / 7,31) | geçti |
| `test_sim_colorized_points` | geçti | geçti |
| `test_sim_navigation` | geçti | geçti |
| `test_sim_hazard` | geçti | geçti |
| `test_sim_ramp_over` | 2/2 | geçti |
| `test_sim_nav_escape` | 2/2 (bilgi; `develop` 0/2) | — |
| `test_sim_survey` | düştü | **düştü** |

- `slopes`: tek düşüş, kapanışta `parameter_bridge` çökmesi (-11). Sürüş geçmişti.
- `test_sim_survey`: `r13-box-large` görevinde "body in keep-out after reaction 0.16 m2"; ölçüt 0. Önceki görevlerden kalan şüpheli tehlike bölgesinin (`inert_01` çevresi) kenarına şerit sonu dönüşünde gövde girdi.
  - Kayıtlardaki önceki 27 `r13-box-large` koşusunda bu değer hep 0,00'dı. Bu ilk kez görüldü.
  - Açıklık, dönüş dinamiğini değiştirmiş olabilir: 0,10 m'de gövde altı dönüşte zemine sürtüyordu.

**Sonraki:** `diag020`, aynı adayla `test_sim_survey` ×3. İhlal tekrarlarsa açıklığın dönüşe etkisi incelenir. Tekrarlamazsa açıklık yeni bir ön kayıtla, survey tekrarıyla sınanır.

**Tanı `diag020`** (2026-12-14 16:00–17:12; aynı aday, `test_sim_survey` ×3): 2/3 geçti.

| Koşu | `r13-box-large` "body in keep-out after reaction" | Not |
|---|---|---|
| 1 | 0,00 m² | geçti |
| 2 | 0,00 m² | geçti |
| 3 | 0,48 m² | düştü; ayrıca `r13-box-small` `partial` |

- 0,15 m açıklıkla 4 survey koşusunun 2'sinde gövde, tepki süresinden sonra şüpheli tehlike bölgesindeydi (0,16 ve 0,48 m²).
- 0,10 m açıklıkla kayıtlı 27 koşuda bu hiç olmadı.
- **Sonuç:** açıklık değişikliği, survey'de tehlike bölgesi kenarındaki dönüşleri güvenlik ölçütünü bozacak şekilde etkiliyor; bu haliyle alınamaz.
- Muhtemel mekanizma (doğrulanmadı): 0,10 m'de gövde altı dönüşte zemine sürtüp dönüşü yavaşlatıyordu; 0,15 m'de yalnız paletler temas ediyor.
- **Sonraki inceleme:** survey dönüşlerinde gerçek konum izi (savrulma, yarıçap) iki açıklıkla karşılaştırılacak. Gerekirse tehlike bölgesi tepki payı ya da sim palet sürtünmesi ayrı bir ön kayıtla ele alınacak.

