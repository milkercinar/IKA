# EXP_SURVEY_009 — kısa sondaj geri çıkışı: çizgiye dönüş ve paralel sondaj başlangıcı (`228edcd`)

## Deney Başlığı

`test_sim_survey` ara sıra `reverse_refused` ile düşüyor. Bu bir gerileme değil, `develop`'ta öteden beri var:

- `nat022` B (r13-pillar);
- `v05/s3` koşu 2 (r13-box-small, sim-v0.5 sürüm denemesi);
- `nav009` (r13-box-small).

Kaba oran: son 28 develop-benzeri koşuda 3 (≈ %10). Diğer survey düşüşleri 0.15 m açıklıkla ilgili; bu deneyin konusu değil.

NAT_022 B günlüğünde ilk kez tanı satırı vardı. Sıra şöyle işledi:

1. Şerit hedefinde araç −9° ile durdu.
2. Hizalama dönüşü yapıldı.
3. 0.15 m'lik ileri sondajda FollowPath, aracı birkaç santimetre yandaki çizgiye çekerken 7.5° döndürdü.
4. Düz geri çıkışta gövdenin arka sol köşesi taranmış şeridin dışına (poligon dışı, kanıtsız bir hücreye) girecekti.
5. Kural geri çıkışı doğru olarak reddetti.

Çizgiye geri dönüş seçeneği hiç denenmedi. `back_out_plan` dönüşün en az 0.2 m kazanmasını istiyor. 0.15 m'lik bir geri çıkış bunu hiçbir zaman sağlayamaz.

Aday `feature/survey-backout-short` `228edcd` (`develop` `b26a733` üstüne):

- `back_out_plan`: geri çıkışın tamamına ulaşan dönüş de kabul edilir.
- `run_probe`: yanal sapma ≤ 0.10 m ise (hassas hedef toleransı) sondaj, aracın içinden geçen paralel çizgide koşar. Bu çizgi daha kısa kalıyorsa koşmaz (r14m3 box-small dersi).
- Ret satırı, çizgiye dönüşe izin olup olmadığını da yazar.

Güvenlik kuralı değişmedi. Geri çıkış ve dönüş yine yalnız geçerli taranmış zemine ya da gövdenin kendi izine girer (AREA_SURVEY_AND_HAZARD_ROUTING kural 3).

Birim testi: `test_short_back_out_still_turns_back_onto_the_line` düzeltme olmadan düşüyor, düzeltmeyle geçiyor. `rover_survey` 90/90.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Ölçütler (hepsi):**
- S1: `test_sim_survey` ×4 → **4/4 `PASSED`**. Hiçbir koşuda `reverse_refused` yok.
- S2: `test_sim_survey_lidar` ×5 → ≥ 4/5.
- S3: birer kez geçer:
  - `test_sim_survey_faults`;
  - `test_sim_survey_battery`;
  - `test_sim_survey_detector_silence`;
  - `test_sim_survey_localization`;
  - `test_sim_gateway_survey`;
  - `test_sim_hazard`.
- S4: `test_sim_terrain_hazard_approach` ×3 → ≥ 2/3.
- Bilgi (ölçüt değil): günlüklerde "turning … back onto the probe line", "back-out … refused" ve "probe shortened" sayıları; survey süreleri (`develop` geçen koşular ≈ 1400–1750 s).

**Karar:**
- Hepsi geçerse aday `develop`'a girer (doğrulayıcılar 6/6).
- Biri düşerse girmez; neden kaydedilir.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası (Gazebo çökmesi, derleme) için. OOM ve saat sıçraması sayılmaz.

**Not:** S1'deki 4/4 tek başına güçlü bir kanıt değildir. Eski kod da 4/4'ü ≈ %65 olasılıkla geçerdi. Asıl amaç gerilemenin olmadığını göstermek; düzeltmenin kanıtı birim testidir. Sonraki B koşularındaki `test_sim_survey` sonuçları ek kanıt olarak buraya eklenir.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/surv009/run.sh`.

**Sıra:** NAT_023 bittikten sonra (`surv009/chain.sh`, `nat023/run.log`'da "ALL_DONE" bekler).

### Ön kayıt değişikliği (2026-12-14 22:07, veriden önce; koşu başlamadı)

**Aday S** `feature/survey-backout-short` `cdc1d46` = `228edcd` + bir düzeltme daha: her survey hedefinden önce gövde ve pay bir tehlike bölgesine değiyorsa önce bölgeden çıkılır (`escape_zones`; bölgelerin dışında etkisiz).

Kök neden diag020 / NAT_020 `r13-box-large` günlüklerinde, açıklık 0.15 m iken:

1. Dedektör anomalinin üstünde beklerken bölge her güncellemede 0.01 m büyüdü (r 0.50 → 0.60). Her artış `replan_growth_m` (0.10 m) eşiğinin altında kaldı.
2. Bu yüzden yeniden planlama ve bölgeden çıkış tetiklenmedi.
3. Nav2 bölgenin içinden yol bulamadı. Gövde, bölge yayımlandıktan 20 s sonra hâlâ içindeydi: 0.48 ve 0.16 m².

Kural gevşemiyor, tepki sıkılaşıyor. S ölçütleri aynı.

**Yeni aşama C** (S'den sonra; açıklık 0.15 m, sahip seçeneği (b)): `feature/survey-fixes-clearance` `623e2b6` = `cdc1d46` + açıklık commit'i `3cc0cd6`.
- C1: `test_sim_survey` ×4 → **4/4 `PASSED`**. Hiçbir koşuda "body in keep-out after reaction" > 0 yok (testin kendi denetimi). Önceki 0.15 m verisi: 4 koşunun 2'sinde ihlal.
- C2: `test_sim_survey_lidar` ×2 → 2/2.
- C3: `test_sim_hazard` ×1 geçer.

**Karar:**
- S geçerse survey düzeltmeleri `develop`'a girer.
- S ve C geçerse açıklık 0.15 m de girer. NAT_020 B'nin geri kalanı 0.15 m ile geçmişti; navigasyon kodu o zamandan beri değişmedi.
- C düşerse açıklık sahip kararına kalır.

## Sonuç

### Aşama S (`cdc1d46`; 01:23:56 – 03:54:26) — **düştü, aday `develop`'a girmiyor**

| Ölçüt | Sonuç | |
|---|---|---|
| S1 `test_sim_survey` ×4 → 4/4, `reverse_refused` yok | **3/4**; `reverse_refused` 0 | düştü |
| S2 `test_sim_survey_lidar` ×5 → ≥ 4/5 | 5/5 | geçti |
| S3 faults, battery, detector_silence, localization, gateway_survey, hazard | 6/6 | geçti |
| S4 `test_sim_terrain_hazard_approach` ×3 → ≥ 2/3 | 2/3 | geçti |

**S1 düşüşü (koşu 2):** `r13-box-small` görevi `partial` (`PARTIAL_UNSCANNED_OR_UNREACHABLE`) bitti; test `completed` bekliyor. Sıra:

1. Delik geçişi 1, sondaj 8/9 (10.45, 0.34, 247°) başarılı.
2. Geri çıkış 1.11 → 0.11 m'ye kısaldı (taranmış zemin / kendi iz kuralı).
3. Sondaj 9/9 (9.98, 0.36) ve iki tekrar geçişi "RPP detected collision ahead → Controller patience exceeded" ile düştü. BackUp da "Collision Ahead" ile çıktı.
4. Sonuç: `hole_not_reached 3`, 0.6 m² rotayla ulaşılamaz.

Bu kip adaya özgü görünmüyor. Aynı `box-small partial` düşüşü `develop` benzeri koşularda iki kez daha görülmüş: `v04c/s2` koşu 1 (`hole_not_reached 21`) ve `diag020` survey koşu 3 (`hole_not_reached 10`). Ancak ön kayıt kesin: S1 düştü, aday girmiyor.

**S4 düşüşü (koşu 1):** `s_south_of_pit` hedefi iptal (6 ≠ 4). Bu bilinen aralıklı hata `nat016`, `nat017` B ve `nav049` koşularında da var.

**Bilgi satırları** (koşu 1–4):
- "back onto the probe line": 4 / 6 / 3 / 7. Düzeltmenin yeni dalı gerçekten çalışıyor; `reverse_refused` 0.
- "probe shortened": 12 / 5 / 8 / 5.
- survey süresi: 1522 / 1515 / 1652 / 1369 s.

**Sonraki:** düzeltme birim testiyle kanıtlı ve S1'deki düşüş başka bir kipten geliyor. Tekrar denemek için yeni ve daha çok koşulu bir ön kayıt gerekir (en az ×8). Bu sürüm denemesinden (EXP_RELEASE_008) sonraya bırakıldı.

### Aşama C (`623e2b6`; 03:54:26 – 05:47:47) — bilgi (S düştüğü için karar dışı)

| Ölçüt | Sonuç |
|---|---|
| C1 `test_sim_survey` ×4 → 4/4 | **3/4** |
| C1 "body in keep-out after reaction" > 0 | hiçbir koşuda yok (bölge uyarısı 0) |
| C2 `test_sim_survey_lidar` ×2 | 2/2 |
| C3 `test_sim_hazard` | 1/1 |

- 0.15 m açıklıkta bölge ihlali bu kez görülmedi. Önceki 0.15 m verisinde 4 koşunun 2'sinde vardı. `cdc1d46`'nın bölge kaçışı işe yarıyor görünüyor.
- **C1 düşüşü (koşu 2):** `r13-box-small` `reverse_refused`. Satır: "back-out 2.05 m refused … heading −20.9 deg off the probe line; 0.1 m step: no blocking cell; turn back onto the line refused". Bu yeni bir yazılım hatası:
  - `back_out_plan` mesafeleri tam uzunluktan 0.1'er azaltarak deniyordu: 2.05, 1.95 … 0.15, 0.05.
  - 0.10 m sığıyordu ama hiç denenmedi.
  - 0.05 m geri çıkış sayılmadığı için sonuç ret oldu.
- **Düzeltme** `fecb6ae` (`feature/survey-backout-short`, 05:50): tam uzunluk, ardından sıfırdan tam adımlar. Kural aynı. `rover_survey` 91/91; yeni test düzeltmesiz düşüyor.
- Açıklık ve survey düzeltmeleri, bu düzeltmeyle birlikte EXP_TERRAIN_NAT_026'da (doğal arazi dahil) yeniden sınanır.
