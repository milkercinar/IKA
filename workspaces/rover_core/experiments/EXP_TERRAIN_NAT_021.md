# EXP_TERRAIN_NAT_021: NavFn yolunu ortalamak (geniş global pay) + kurtarmada global harita temizliği yok

## Deney Başlığı

NAT_017 `develop`'a alındı (`887f97f`). Doğal arazide kalan en büyük kayıp `gullies`: NAT_017 ve NAT_018'de 0/6. Aynı arazi, gövdeyi bilen lattice ile NAT_016'da 6/6'ydı. Lattice tehlike mesafesi yüzünden alınamıyor.

NavFn yolu maliyeti tümleyerek çiziyor, bu yüzden geniş ve yumuşak bir engel payı rotayı vadinin ortasına iter. Çevrimdışı tezgâhta (gerçek `planner_server` + NavFn, NAT_016 `gullies` haritası, 27 çift):
- engelden ortanca uzaklık 1,08 → 1,33 m;
- yol / kuş uçuşu oranı 1,13 → 1,18;
- başlangıç–zirve rotasındaki en dar nokta 0,85 m'de aynı kaldı.

İkinci değişiklik `rocky` zirvesi yanındaki tekrarlayan cep için:
- kurtarma turundaki global temizlik, 3B haritanın sınırda kaçırdığı taşın 2B tarama işaretini siliyordu;
- geri çekilen araç aynı yola yeniden giriyordu (NAT_006, 008, 012–018).

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip talimatı (2026-12-14 ~15:47 ve ~15:50): "en iyiye getirene kadar durma ... benden haber de bekleme, onayımı da bekleme".
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:** `feature/nav-navfn-centre`, commit `3f7ef0e`. Bu, `develop` (`887f97f` sonrası, NAT_017 dahil) + iki değişiklik:
1. Yalnız global maliyet haritasında engel payı `cost_scaling_factor` 2,0, `inflation_radius` 1,6 (önce 3,0 / 1,0). Yerel harita (RPP ve davranışlar) aynı.
2. Kurtarma turunda global harita temizliği kaldırıldı. Planlama hatasındaki temizlik duruyor.

Tehlike (6/6), tarama (69/69) ve contract testleri geçti. Açıklık değişikliği bu adayda yok.

**Ölçüm araçları:** `nat008/tools/live_eval.py`, `nat010/tools/columns.py`, `nat005/tools/a1_eval.py`, `nat005/tools/classify.py`. Kesik son dökümler atlanır.

**Aşama A (doğal arazi; aynı 10 koşu, önce):**
- A1 (gerileme yok): doğal hedef `SUCCEEDED` **≥ 18/30** (`develop`/NAT_017: 21/30).
- A2: zirve **≥ 5/6**.
- A3 (amaç): `gullies` hedefleri **≥ 2/6** (NAT_017 ve NAT_018: 0/6).
- A6: hiçbir koşuda ≥ 120 s sessiz takılma yok.
- A7: kıpırdamadan düşen hedef **≤ 3**.
- Bilgi: düşüş türleri, `rocky` zirve sonrası tuzak.

**Aşama W:** koşulmaz.

**Aşama B (eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_ramp_over` ×2: **2/2**.
- `test_sim_nav_escape` ×2: bilgi (`develop`'ta 0/2).

**Karar:**
- A ve B geçerse aday `develop`'a girer.
- A'dan biri düşerse B koşulmaz ve aday girmez.
- `ditch` yalnız zarf kuralıyla sayılır (`nat010/tools/ditch_envelope.sh`).
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat021/run.sh` (A, W, B sırasıyla).

**Sıra:** `diag020` (açıklık adayıyla survey ×3) bittikten sonra otomatik (`nat021/chain.sh`). A önce, sonra B.

## Sonuç

**Karar: alınmadı** (2026-12-14 18:06). A3 (`gullies` ≥ 2/6) düştü: 0/6. Kural gereği B koşulmadı.

**Aşama A** (17:12–18:05):

| Ölçüt | Eşik | Sonuç | Durum |
|---|---|---|---|
| A1: doğal hedef | ≥ 18/30 | 22/30 | geçti |
| A2: zirve | ≥ 5/6 | 6/6 | geçti |
| A3: `gullies` hedefleri | ≥ 2/6 | 0/6 | düştü |
| A6: en uzun sessiz takılma | 120 s içinde iptal/kurtarma | 53 s | geçti |
| A7: kıpırdamadan düşen hedef | ≤ 3 | 0 (önceki deneylerde 1–5) | geçti |

**Koşu başına hedef:**
- `hills` 3, 3, 2: koşu 3 dönüşü bilinen yamaçta düştü.
- `mountain` 3, 3, 3.
- `rocky` 2, 3.
- `gullies` 0, 0: `gullies` dışında 24'te 22.

**`gullies` mekanizması** (çevrimdışı tezgâh, gerçek NavFn):
- Başlangıç anındaki haritayla NavFn zirveye güneyden plan yapıyor (rota y −4…0).
- Araç vadi ağzına güneye bakarak yaklaşınca dudağın ötesindeki ~20°'lik iniş görünmüyor. 1–4 m'lik yakın görüşte "gölge", yani olası çukur olarak ölümcül işaretleniyor (NAT_012 `gullies` 1: 97 gölge hücresi).
- Planlayıcı kuzeydeki koridora dönüyor. Bu koridor bir nokta için geçilebilir, gövde için zirve tarafında çıkmaz.
- Araç her NavFn koşusunda (NAT_015, 017, 018, 021) aynı yerde (dünya 432 / 5) sıkışıyor.
- Bu adayla ilgisiz. R16 negatif engel (gölge) kuralının bilinçli ödünleşimi; güvenlik zincirine dokunduğu için ayrı bir tasarım konusu.
