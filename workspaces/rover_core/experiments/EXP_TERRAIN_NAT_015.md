# EXP_TERRAIN_NAT_015: hata düzeltmeleri seti — sütun, harita çerçevesinde ilerleme, kaçış (+ öncesinde yerel harita temizliği)

## Deney Başlığı

NAT_008–014 doğal arazi paketleri hedef ölçütünü (≥ 23/30) geçemedi. Sonuçlar 18, 19, 20 ve NAT_014'te en fazla 22/30. Kalan düşüşler araziye özgü, tekrarlanan tuzaklardan geliyor:
- `rocky` zirvesinin yanındaki cep;
- `gullies` dönüşünde koridor çıkışı;
- `hills`'te yan eğimde palet kayması;
- `hills`'te 0,111 m taşa gövdeyle oturma (simdeki gövde altı açıklığı 0,10 m).

Paketin parçalarından üçü bu süreçte her seferinde kendi mekanizma ölçütünü geçti. Bunlar performans ayarı değil, hata düzeltmesi:

| Parça | Ne düzeltiyor | Kanıt |
|---|---|---|
| Sütun kaydırma (`lower_columns`, `cell_column_lowering`) | Yüksek bir ilk dönüşe sabitlenen voksel sütunu gerçek zemini kalıcı olarak düşürüyordu: koşu başına 0–117 (ortanca 48) sütun, kalıcı "görülmemiş" yamalar, map gate durdurması | NAT_011–014'te ortanca 3,5–4,5; `hills` yaması kalktı |
| Harita çerçevesinde ilerleme denetçisi | Palet kayması odom'da ilerleme sayılıyordu; 1100–1800 s sessiz takılma, NAT_010 `hills` 1'de 20+ dakika | NAT_005, 011–014: en uzun sessiz takılma 5–63 s |
| EscapeBackUp + öncesinde yerel harita temizliği | Dolgulu gövde bir engel işaretine değince bütün Nav2 hareketleri reddediliyordu (`test_sim_nav_escape`'in tarif ettiği kilitlenme). Kaçış, LiDAR kör bölgesindeki bayat işaretler yüzünden de reddediliyordu | Kaçış kabul oranı: NAT_013'te `rocky` 1 + `gullies` 2'de 2/16 → NAT_014'te `rocky` 1 3/3, `rocky` 2 6/6, `gullies` 2 4/6 |

Bu set NavFn ve eğim sınırlı zeminle kalır. Düzlem zemini, State Lattice ve maliyet ayarları ayrı (deneysel) kalır.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip yetkisi (2026-12-13 ~05:45): "en iyi çalışan sürümü çıkarmalıyız ... onay beklemeden devam et". Ek talimatlar: "tamam devam et durma", "tamam devam et, durma".
- Kaçış ADR'si 2026-12-10'da kabul edildi. Kaçış öncesi yerel harita temizliği kaçış kuralını değiştirmez: yeni kaplanan ölümcül/bilinmeyen hücre yine reddedilir ve aracın geri map gate'i yürürlükte kalır.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-bugfix-set`, commit `be07c63` (`develop` `cf49694` üzerinde). Birim testleri 71/71.
- Değişen dosyalar:
  - `map_projection.py` / `.yaml` (`cell_column_lowering`), `terrain_hazards.py`;
  - ilerleme denetçisi eklentisi ve `nav2_simulation.yaml` `progress_checker`;
  - EscapeBackUp eklentisi, `behavior_server` ayarı, iki davranış ağacı (BackUp → yerel harita temizliği + `escape_backup`);
  - `CMakeLists.txt`, `package.xml`.
- Planlayıcı (NavFn), maliyet haritaları, eşikler, 2B tarama, güvenlik zinciri ve contract değişmez.

**Taban:** `develop` doğal hedef 19/30, 21/30, 17/30 (NAT_003/004/005 A); NAT_003 sessiz takılmalar 1101–1748 s.

**Aşama A (doğal arazi; NAT_006–014 ile aynı 10 koşu, harita dökümüyle):**
- A1 (gerileme yok): doğal hedef `SUCCEEDED` **≥ 17/30**.
- A2: `hills` + `mountain` zirve **≥ 5/6**.
- A5 (sütun): 5 m'den fazla yukarı sabitlenmiş sütun, koşu başına ortanca **≤ 5** (`nat010/tools/columns.py`; taban 48–52).
- A6 (sessiz takılma, NAT_005 A1 aynen): hiçbir koşuda ≥ 120 s, gerçek konumda < 0,3 m hareket ve hiç iptal/kurtarma görülmeyen dönem yok.
- A7 (kilitlenme): `status 6` ile biten ve hedef süresince ≤ 0,5 m sürülen hedef **≤ 3**.
- Bilgi: kaçış çağrıları / tamamlanma / ret nedenleri (hücre, maliyet).

**Aşama W (`natural_terrain_3`, ×2):** bilgi.

**Aşama B (eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_ramp_over` ×2: **2/2**.
- `test_sim_nav_escape` ×2: bilgi (`develop`'ta 0/2).

**Karar:**
- A1, A2, A5, A6, A7 ve B geçerse set `develop`'a girer.
- Biri düşerse girmez.
- Erken durdurma: A'dan biri düşerse B koşulmaz.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Sıra:** NAT_014 (A, W, B) bittikten sonra.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat015/run.sh` (A, W, B sırasıyla).

## Sonuç

**Karar: alınmadı** (2026-12-13 21:41). A7 düştü. Kural gereği B koşulmadı; W bilgi olduğu için o da atlandı (A 21:40'ta bitti).

**Aşama A** (20:29–21:40):

| Ölçüt | Eşik | Sonuç | Durum |
|---|---|---|---|
| A1: doğal hedef | ≥ 17/30 | 17/30 | geçti |
| A2: zirve | ≥ 5/6 | 5/6 | geçti |
| A5: yüksek sütun ortancası | ≤ 5 | 1,5 | geçti |
| A6: sessiz takılma | 120 s içinde iptal/kurtarma | yok (en uzun 77 s, olaylı) | geçti |
| A7: kıpırdamadan düşen hedef | ≤ 3 | 4 | düştü |

**Koşu başına hedef:**
- `hills` 2, 2, 2: üç dönüş de başlangıç yakınındaki yan eğim bölgesinde düştü.
- `mountain` 3, 1, 0.
  - Koşu 2: zirvenin 0,11 m yanındaki 0,183 m'lik taşa gövdeyle oturdu (NAT_003'teki 1800 s takılmayla aynı taş).
  - Koşu 3: zirve yolunda 20 m kala sıkıştı; kalan hedefler 23 s'de düştü.
- `gullies` 1, 2.
- `rocky` 3, 1: `rocky` 2'de zirve sonrası bilinen tuzak.

Düşüş türleri: `collision` 8, `other` 5.

**Bağlam** (bilgi, karar değişmez): kıpırdamadan düşen hedef sayıları.

| Deney | Sayı |
|---|---|
| `develop` NAT_003 / 004 | 2 / 2 |
| NAT_005 (ilerleme denetçisi) | 4 |
| NAT_006 | 3 |
| NAT_008 | 5 |
| NAT_012 / 013 | 4 / 5 |
| NAT_014 (lattice + kaçış öncesi temizlik) | 1 |
| NAT_015 | 4 |

- Bu sette 4, `develop`'un aralığının (2–4) içinde. Eşik (≤ 3) ön kayıtta öyle yazıldığı için karar değişmez.
- Kilitlenmeyi en çok azaltan NAT_014 paketi oldu (lattice dahil).
- Düzlem zemini olmadan `mountain` zirvesindeki 0,18 m taş araca oturtuyor. NAT_012–014'te `mountain` 9/9'du.

**Sonraki:** NAT_016. NAT_014 paketinin (bundle-3) yeni ve tam bir koşusu (A, W, B), gerçekçi "gerileme yok + mekanizma" ölçütleriyle.
