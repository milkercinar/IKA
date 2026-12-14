# EXP_TERRAIN_NAT_010: doğal arazi paketi — düzlem zemini + sütun düzeltmesi + State Lattice

## Deney Başlığı

NAT_003–008'de doğal arazide hedef düşüşlerinin birkaç bağımsız nedeni var. Tek tek denenen her aday, öteki düzeltilmemiş nedenler yüzünden hedef ölçütünü geçemiyor. Örnek: NAT_008'in ilk 9 hedefinden 4'ü geçti ve düşüşlerin hiçbiri adaydan değildi.

| Neden | Belirti | Düzeltme |
|---|---|---|
| 1. Taş tutarsızlığı | 2B tarama 0,15–0,25 m taşları engel görüyor, 3B harita çoğunu görmüyor; RPP "collision ahead" | Sağlam yerel düzlem zemini (NAT_008 adayı, `232b5a8`) |
| 2. Sütun hatası | Hücre sütunu ilk dönüşün 5 m altına sabitleniyor ve hiç kaymıyor. İlk dönüş yüksekse (anlık konum hatası, taç) gerçek zemin sütunun altında kalıyor, hücre sonsuza dek "görülmemiş" | Sütunun altına dönüş düşünce sütun aşağı kayar, sayımlar korunur (`adc0a66`, `783e4a1`; birim testli) |
| 3. Gövdeyi bilmeyen planlayıcı | NavFn yalnız merkez hücre için planlıyor; dar sırtta gövde köşeleri ölümcül hücrelere değiyor (`ridge` 0/3) | State Lattice (NAT_009 adayı, `63ba66b`) |

**Sütun hatasının ölçüsü:**
- NAT_008 `hills` 1'de 43 hücre 12 m yukarıya sabitlenmişti; dönüş hedefi map gate'te kaldı.
- NAT_003–008'de 9×9 komşuluğundan 5 m'den fazla yukarı sabitlenmiş sütun: koşu başına 0–117, ortanca 48.

Paket bu üçünü birlikte sınar. Her parçanın kendi işini yaptığı ayrı bir mekanizma ölçütüyle denetlenir.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip yetkisi (2026-12-13 ~05:45): "en iyi çalışan sürümü çıkarmalıyız ... onay beklemeden devam et". Ek talimat: "tamam devam et durma".
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-natural-bundle`, commit `7bc0e6c` (`develop` `7f678b1` üzerinde, üç dalın birleşimi; birim testleri 61/61).
- 2B tarama dilimi, eşikler, güvenlik zinciri (map gate, tilt guard) ve contract değişmez.
- **Veri öncesi koşul:** NAT_008 aşama A'da A3 (yanlış engel) düşerse düzlem zemini paketten çıkarılır. Paket, veri toplanmadan o haliyle yeniden kurulur ve commit buraya yazılır.

**Ölçüm araçları:**
- `~/ika_r18_runs/nat008/tools/live_eval.py`: yayınlanan engel katmanı.
- `~/ika_r18_runs/nat010/tools/columns.py`: son dökümde `z_ref`'i 9×9 ortancasından 5 m'den fazla yukarıdaki sütunlar.
- `nat005/tools/classify.py`: düşüş türleri.

**Aşama A (doğal arazi; NAT_006/008 ile aynı 10 koşu, harita dökümüyle):**
- A1: doğal hedef `SUCCEEDED` **≥ 23/30** (taban 16–21/30).
- A2: `hills` + `mountain` zirve **≥ 5/6**.
- A3 (taş): 0,15–0,20 m taş yakalama **≥ %36**, 0,20–0,25 m **≥ %55** (taban %18 / %27–30).
- A4 (yanlış engel):
  - 0,10–0,15 m taş yakalama **≤ %25**.
  - Taş ve ağaçtan uzak, sürülmüş hücrede engel toplamı **≤ 60**.
- A5 (sütun): 5 m'den fazla yukarı sabitlenmiş sütun, koşu başına ortanca **≤ 5** (taban 48).

**Aşama W (`natural_terrain_3`, ×2):** `ridge`, `basin`, `benches`.
- W1: `ridge` hedef **≥ 3/6** (taban 0/3).
- Bilgi: `basin`, `benches`.

**Aşama B (eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_nav_escape` ×2 ve `test_sim_ramp_over` ×2: **2/2**.

**Karar:**
- Hepsi geçerse paket `develop`'a girer. Sonraki sim sürümünün adayı olur; `main`/etiket için sahip onayı gerekir.
- A ya da W'den biri düşerse sonraki aşamalar durdurulur ve paket girmez. Düşen parça mekanizma ölçütünden belirlenir; kalan parçalar yeni bir ön kayıtla sınanır.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Sıra ve ortam:**
- NAT_008 aşama A bittikten sonra (B'si koşulmaz ya da durdurulur). NAT_009 ve NAT_007 tek başına koşulmaz.
- `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat010/run.sh` (A, W, B sırasıyla).

## Sonuç

**Karar: durduruldu, paket hakkında karar yok** (2026-12-13 12:33, yalnız 1 koşudan sonra). Yerine EXP_TERRAIN_NAT_011 geçer: aynı paket + harita çerçevesinde ilerleme denetçisi.

**Ne oldu (`hills` 1, 12:00–12:33):**
- Zirveye ulaşıldı (yaklaşık 4 dakika).
- Geçiş hedefinde araç (25,0; -6,2) noktasında 0,111 m'lik bir taşa gövdesiyle oturdu. Simdeki gövde altı açıklığı 0,10 m.
- 20+ dakika şöyle kaldı:
  - gerçek konum hızı ~0 (`/sim/ground_truth/odometry`);
  - palet odometrisi 0,4 m/s (`/sensors/odometry/wheel`);
  - denetleyici 0,3 m/s ileri komut veriyordu;
  - güvenlik kapıları açıktı (`/vehicle/status`).
- Nav2'nin ilerleme denetçisi odom'a baktığı için hiç iptal olmadı, kurtarma da çalışmadı. Bu, NAT_003'teki sessiz takılmanın aynısı.
- NAT_005'in adayı (harita çerçevesinde ilerleme denetçisi) bu durumu çözüyordu: A1 geçmişti, en uzun sessiz takılma 44 s. Pakette eksikti.

**Mekanizma gözlemleri** (tek koşu, karar için değil):
- Sütun düzeltmesi çalışıyor: koşu boyunca 131 sütun aşağı kaydırıldı.
- Harita döngüsü normal.
- Lattice planlayıcı canlı sistemde yüklendi ve yol verdi (`/plan` 20 pozlu, seyrek).
- Kısmi test günlüğü kaydedilmedi; harita dökümleri `~/ika_r18_runs/nat010/a_hills_1/layers`.
