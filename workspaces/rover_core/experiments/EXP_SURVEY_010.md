# EXP_SURVEY_010 — tarama ağacında `EscapeBackUp` (kutu dibi kilidi) + survey düzeltmeleri (`bd56b5e`)

## Deney Başlığı

`test_sim_survey` düşüşleri üç türe ayrılıyor (geçmiş 36 survey koşusu, `~/ika_r18_runs`):

1. **`reverse_refused` (4 koşu):** `228edcd` düzeltti (EXP_SURVEY_009 S: 0).
2. **0.15 m açıklıkta gövde yasak bölgede kaldı (2 koşu):** `cdc1d46` düzeltti (EXP_SURVEY_009 C sınıyor).
3. **Kutunun dibinde kilit, `box-small partial` (3 koşu):** EXP_SURVEY_009 S koşu 2, `diag020` koşu 3, `v04c/s2`.

Üçüncü türün sırası (S koşu 2):

1. Sondaj, aracı kutunun yanına kadar sürdü ("RPP detected collision ahead").
2. Planlı geri çıkış 0.11 m'ye kısaldı.
3. Sonraki hedefler "collision ahead → patience exceeded" ile düştü.
4. Tarama ağacının kurtarma `BackUp`'ı her seferinde "Collision Ahead - Exiting DriveOnHeading" ile hemen düştü. Nav2 `BackUp` durduğu pozdaki ayak izini denetliyor; gövde ölümcül hücreye değdiği için hareket hiç başlamadı.

Düz `BackUp`'ın "Collision Ahead" ile düşmesi:

| Koşular | Görülen koşu | Toplam |
|---|---|---|
| düşen 8 koşu | 4 | 76 |
| geçen 28 koşu | 3 | 3 |

Operatör ağaçları bu kilidi 12-10'dan beri `EscapeBackUp` ile çözüyor (ADR 2026-12-10). O ADR tarama ağacını bilerek dışarıda bırakmıştı.

**Aday** `feature/survey-escape-backup` `bd56b5e` = `cdc1d46` (`228edcd` + bölge kaçışı) + tarama ağacında yerel harita temizliği ve ardından `escape_backup`. Önerilen ADR eki: DECISIONS.md 2026-12-15 "Sıkışmadan Kaçış Eki". Birim testi `rover_survey` 90/90; tarama ağacındaki her `BackUp` kaçış eylemine gidiyor.

Değişmeyenler:
- güvenlik zinciri: araç geri kapısı, Collision Monitor;
- tarama kuralı 3 (planlı geri çıkış);
- eşikler.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Ölçütler (hepsi):**
- E1: `test_sim_survey` ×6 → **6/6 `PASSED`**. Hiçbir koşuda `reverse_refused` yok, hiçbir koşuda "body in keep-out after reaction" > 0 yok.
- E2: `test_sim_survey_lidar` ×3 → ≥ 2/3.
- E3: birer kez geçer:
  - `test_sim_survey_faults`;
  - `test_sim_survey_battery`;
  - `test_sim_survey_detector_silence`;
  - `test_sim_survey_localization`;
  - `test_sim_gateway_survey`;
  - `test_sim_hazard`.
- E4: `test_sim_terrain_hazard_approach` ×3 → ≥ 2/3.
- Bilgi (ölçüt değil): "Collision Ahead - Exiting DriveOnHeading" sayısı (beklenen 0, çünkü düz `BackUp` artık çağrılmıyor); "EscapeBackUp: … Exiting" sayısı; çizgiye dönüş ve kısaltma sayıları; survey süreleri.

**Karar:**
- Hepsi geçerse aday, sahip ADR ekini onayladıktan sonra `develop`'a girer (doğrulayıcılar 6/6).
- Biri düşerse girmez; neden kaydedilir.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası (Gazebo çökmesi, derleme) için. OOM ve saat sıçraması sayılmaz.
- Koşudan önce `develop`'a açıklık/survey düzeltmesi girerse (NAT_026), aday yeni `develop` üstüne taşınır. Bu, değişikliği bozmayan ve tarihi yazılan bir veri öncesi ektir.

**Not:** E1'deki 6/6 tek başına güçlü bir kanıt değildir. `develop`'ın survey geçme oranı yaklaşık %85; 6/6'yı yaklaşık %38 olasılıkla geçerdi. Amaç gerilemenin olmadığını ve üç düşüş türünün görülmediğini göstermek.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/surv010/run.sh`.

**Sıra:** `sim-v0.6` listesi (EXP_RELEASE_008) ve NAT_026'dan sonra, NAT_025'ten önce (`v06/chain3.sh` yerine geçen kuyruk).

### Ön kayıt değişikliği (2026-12-15 05:50, veriden önce; koşu başlamadı)

- **Aday** `c77b2fe` = `bd56b5e` + `fecb6ae` (geri çıkış mesafeleri sıfırdan tam adımlarla; EXP_SURVEY_009 C koşu 2'nin `reverse_refused` hatası). Ölçütler aynı.
- NAT_026 alınırsa aday, koşudan önce yeni `develop` üstüne taşınır (açıklık 0.15 m dahil). Bu da ölçütleri değiştirmez.

### Ön kayıt değişikliği (2026-12-15 09:21, veriden önce; koşu başlamadı)

- Sıra: `sim-v0.6` listesi → NAT_025 → NAT_026 → EXP_SURVEY_010 → NAT_024 (`~/ika_r18_runs/v06/chain5.sh`). Neden: EXP_RELEASE_008 `slopes` 7/10; NAT_025 rampa tepesindeki sahte engelleri hedefliyor.
- NAT_025 (ya da bundan önceki bir deney) `develop`'a girerse aday, koşudan önce yeni `develop` üstüne taşınır. Kuyruk bu deney için bir başlatma dosyası (`GO`) bekler; taşıma bittikten sonra konur.
- Ölçütler değişmez.

## Sonuç

**Koşu:** 2026-12-15 23:26:36 – 2026-12-16 02:32:12, aday `c77b2fe`, `~/ika_r18_runs/surv010/e/`.

| Ölçüt | Sonuç | Durum |
|---|---|---|
| E1 `test_sim_survey` ×6 | 5/6 `PASSED`; koşu 6 `FAILED` (`r13-pillar`, `hole_reverse_refused 1`) | **düştü** |
| E1 "body in keep-out after reaction" > 0 | 0 koşu | geçti |
| E2 `test_sim_survey_lidar` ×3 | 3/3 | geçti |
| E3 faults, battery, detector_silence, localization, gateway_survey, hazard | 6/6 | geçti |
| E4 `test_sim_terrain_hazard_approach` ×3 | 3/3 | geçti |

**Karar: aday `develop`'a girmez.** ADR eki (tarama ağacında `EscapeBackUp`) sahip tarafından kabul edilmişti; kabulü bu deneyin geçmesine bağlıydı. Ek uygulanmadan bekliyor. İkinci deneme yok: düşüş bir altyapı hatası değil.

**Bilgi (ölçüt değil):**
- Düz `BackUp` "Collision Ahead - Exiting DriveOnHeading": **0** (eski 8 düşen koşuda 76 kez).
- "Exiting EscapeBackUp": 0.
- Çizgiye dönüş: 29. Geri çıkış kısaltma: 3.
- `r13-box-small` 6/6 `completed`, ilerleme %100. Üçüncü düşüş türü (kutu dibi kilidi) görülmedi.
- `r13-box-large` 5 koşuda `partial` (testin kabul ettiği sonuç), 1 koşuda `completed`.
- Survey süreleri 1357–1507 s.

**Düşüşün nedeni (koşu 6, `r13-pillar`, delik geçişi 1 sondaj 3):**
- Sondaj (0.64, −2.13) noktasından 338° yönünde ~3.4 m sürdü. Araç çizginin üstünde (3.77, −3.33) noktasında durdu, ama yönü çizgiden **26.7°** saptı.
- 1.85 m geri çıkış reddedildi: ilk 0.1 m adım, sol arka köşede (gövde çerçevesi u −0.66, v 0.35 m) ne taranmış ne de aracın kendi izi olan 1 hücreye giriyordu.
- Çizgiye geri dönüş de reddedildi (yerinde dönüş taranmamış yeri süpürüyordu). `back_out_plan` zaten en fazla 0.35 rad (20°) dönüşü deniyor.
- Survey yine %100 ilerlemeyle `completed` bitti, gövde taranmamış yere girmedi. Ret güvenli davranış; düşüşün tek nedeni testin "hiç `reverse_refused` olmasın" koşulu.
- Bu, `reverse_refused`'un dördüncü alt türü: büyük yön sapması + dönüşün de sığmaması. Önceki üç alt tür (`228edcd`: dönüş yok, NAT_022: kazanç eşiği, `fecb6ae`: adım sayımı) ayrı ayrı düzeltilmişti.
- Kök neden düz geri çıkış. Araç eğri bir izle ilerleyip ucunda saparsa, düz geri gidiş izin dışına taşar. Kalıcı çözüm adayı: sondajın kendi izini geriye doğru izlemek (izden geri çıkış). Bunun için ayrı bir deney ön kaydı gerekiyor.
