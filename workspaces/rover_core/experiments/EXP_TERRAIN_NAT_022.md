# EXP_TERRAIN_NAT_022: NAT_021 adayı yeniden — önce eski parkurlar, sonra doğal arazi (`gullies` ölçüt dışı)

## Deney Başlığı

NAT_021 (`3f7ef0e`: yalnız global haritada geniş engel payı + kurtarmada global temizlik yok) A'da:
- 22/30, zirve 6/6, kıpırdamadan düşen hedef 0;
- `gullies` dışında 24'te 22.

Yalnız ön kayıtlı amaç ölçütü (`gullies` ≥ 2/6) düştü. `gullies` darboğazının nedeni bu adayla ilgisiz: vadi ağzında gölge kuralı (NAT_021 sonucu).

Bu deney aynı adayı yeni verilerle sınar. Ölçüt `develop`'tan geride kalmamak ve kilitlenme/zirve ölçütleridir; `gullies` bilgi olarak raporlanır.

**B önce koşulur**, çünkü asıl risk survey'de: koddaki R16 notuna göre global engel payını 1,5 m'ye çıkarmak survey rotalarını kutu ve direklerden fazla uzak tutmuş ve `pillar` `partial` bitirmişti.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip talimatı: "en iyiye getirene kadar durma ... onayımı da bekleme".
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:** `feature/nav-navfn-centre`, commit `3f7ef0e`. Bu, `develop` (`887f97f` sonrası, NAT_017 dahil) + iki değişiklik:
1. Yalnız global maliyet haritasında engel payı `cost_scaling_factor` 2,0, `inflation_radius` 1,6 (önce 3,0 / 1,0). Yerel harita (RPP ve davranışlar) aynı.
2. Kurtarma turunda global harita temizliği kaldırıldı. Planlama hatasındaki temizlik duruyor.

Tehlike (6/6), tarama (69/69) ve contract testleri geçti. Açıklık değişikliği bu adayda yok.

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

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat022/run.sh` (A, W, B sırasıyla).

**Sıra:** hemen; B önce, sonra A (`nat022/run.sh`).

## Sonuç

**Karar: alınmadı** (B düştü; A koşulmadı, `stop_before_a.sh` 21:56:28'de durdurdu). Aday `3f7ef0e` `develop`'a girmez.

Aşama B (18:07–21:56):

| Test | Sonuç | Ölçüt |
|---|---|---|
| `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar` | her biri 5/5 | geçti |
| `hazard_approach` | 4/5 | geçti; 5. koşuda Gazebo çöktü (exit −11), "no ground truth" |
| `ditch` ×3 (zarf kuralı) | 3/3 (x−137 = 7.67 / 7.47 / 7.57, \|y−44\| = 0.24 / 0.17 / 0.22) | geçti |
| `test_sim_survey` | **FAILED** | düştü |
| `colorized_points`, `navigation`, `hazard` | geçti | geçti |
| `ramp_over` ×2 | 2/2 | geçti |
| `nav_escape` ×2 | 2/2 (bilgi) | — |

`test_sim_survey` r13-pillar'da `reverse_refused` ile düştü (1506 s). Tanı satırında:

- 0.15 m'lik bir sondaj, hattından 7.5° sapmış olarak bitti.
- Düz geri çıkışta gövdenin arka sol köşesi, poligon dışında kanıtsız bir hücreye (2.00, −3.40) girecekti.

Bu düşüş adaydan bağımsız. Aynı hata `develop`'ta da görüldü: `v05/s3` koşu 2 ve `nav009`, son 28 koşunun 3'ü. Kökü sondaj sırasındaki yön sapması ve `back_out_plan`'deki 0.2 m'lik kazanç eşiği. Düzeltme ayrı deneyde: EXP_SURVEY_009, aday `228edcd`. Ön kayıt kuralı gereği aday yine de alınmadı; ölçüt değiştirilmedi.

Sonraki adım: genişletilmiş global inflation'ı (`cost_scaling` 2.0, yarıçap 1.6) içermeyen, yalnız "global temizleme yok" adayı NAT_023 (`5bf407f`), 21:56:32'de başladı.
