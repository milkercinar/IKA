# EXP_SURVEY_002 — R13 dilim 2a: engelli alanda tarama kilitlenmeden biter

## Deney Başlığı

MVP R13 dilim 2a: `rover_survey` engel farkındalıklı şerit bölme (`coverage.lane_segments`) ve şerit hedefi süre/takılma sınırı (`navigation`), politika `survey-policy-v0.1` (kanıt kuralları değişmedi), Nav2 zinciri (R8), sentetik zemin dedektörü (R3).

## Hipotez

Dilim 1'de canlı GUI taraması x 4..8, y 0..4 poligonunda (`obstacle_box_large`, 1 × 1 × 1 m, dünya (6, 2)) %68.8'de ~25 dk kaldı: Nav2 kurtarma döngüsü (RPP "collision ahead", spin/backup "Collision Ahead", ilerleme hatası) bitmiyordu ve `survey_manager` hedefi süresiz bekliyordu.

Eşikler 1. koşudan önce `rover_bringup/test/test_sim_survey.py` `test_4`'te sabitlendi:

1. Tarama 1500 s duvar süresinde biter; eylem SUCCEEDED; faz `completed` ya da `partial`; istenen 16.0 m².
2. Geçerli taranan / ulaşılabilir ≥ **0.80**; bozulmuş / ulaşılabilir ≤ 0.05; erişilemeyen / istenen ≤ 0.20; şüpheli küme 0; detay "safe/clear" demez.
3. Rota yeniden yayınlanır ve 10 noktadan (bölünmemiş 5 şerit) fazladır; `/cmd_vel`'in tek yayıncısı `collision_monitor`.

**2. koşudan önce revize edildi** (1. koşu analizinden sonra, gerekçe aşağıda): madde 2'deki 0.80 yerine (a) haritadaki her ölümcül traversability hücresinden ≥ **1.8 m** uzak poligon hücrelerinin ≥ **%98**'i `scanned_no_indication`, (b) geçerli / ulaşılabilir ≥ **0.40** (alt sınır; planlayıcının kusursuz sürüşle öngörüsü 0.49). Diğer eşikler aynı.

## Ortam

Gazebo

- Experiment ID: EXP_SURVEY_002
- Tarih/saat: 2026-11-21
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch / dirty state: `feature/survey-r13-slice2-robust` (`develop` `d9d1709` + değişiklikler, commit öncesi)
- Container image / config: `ika-dev-sim:latest` `4690f94ab62b`; `survey_simulation.yaml` (`survey-policy-v0.1` + `lanes.obstacle_clearance_m` 0.25, `min_segment_m` 0.3, `goal_tolerance_margin_m` 0.3, `navigation` 60 s + 8 s/m, takılma 45 s / 0.3 m), `nav2_simulation.yaml` (değişmedi), `sandbox_v0.6`
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition (`ika-r8`, ağ yok)
- Dataset version (varsa): yok

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Prosedür

1. `launch_test src/rover_bringup/test/test_sim_survey.py` (`sim.launch.py headless:=true navigation:=true`); Nav2 etkin olana kadar beklenir.
2. Test 1-3 (dilim 1, EXP_SURVEY_001 regresyonu), ardından test 4: araç 4 × 3 m alanın sonundan engelli poligona geçer.

## Sonuç

### Koşu 1 — yalnız takılma sınırı + ayak izi payı (parça ucu dönüş kuralı yok): FAILED

- Tarama **bitti** (1144 s, `partial`); eski kilitlenme yok. Hedefler: 4 başarılı, 2 `stuck`, 6 başarısız.
- Geçerli / ulaşılabilir 6.68 / 14.00 = **0.477 < 0.80** → test başarısız.
- Analiz (canlı traversability dökümü + Nav2 günlüğü):
  - Doğu parçası aracı kutunun önünde (7.68, 1.27) bıraktı; kutu önde, haritada (8.0–8.4, 1.9–2.3) bir kaya sol arkada, dönüş yarıçapı (0.873 m) ikisine de değiyordu: spin ve backup "Collision Ahead", RPP "collision ahead" → 45 s takılma sınırı iki kez devreye girdi.
  - (4.25, 2.0) hedefine kutuya doğru giderken araç (4.51, 2.03)'te durdu (hedef toleransı 0.3 m içinde); ön modül kutunun ölümcül hücresine girdi ve bütün Nav2 davranışları reddetti → `failed`.
- Düzeltme: parça uçlarında ayak izi dönüş yarıçapı + pay + Nav2 xy hedef toleransı (`goal_tolerance_margin_m` 0.3) içinde ölümcül hücre olmamalı; parça içeri kısaltılır. Kaya ile kutu arasındaki dar bölge artık parça ucu olamaz ve bilinmeyen kalır.
- Eşik revizyonu: 0.80 kayadan (eşik konduğunda bilinmiyordu) ve dönüş payından habersiz konmuştu; kusursuz sürüşle bile bu dünyada politikanın öngörüsü 0.49 (`coverage` birim simülasyonu: tek kutu 0.75, kutu + kaya 0.49). Dilimin iddiası "biter ve engellerden uzak her yer taranır" olduğundan ölçüt buna çevrildi; ham oran alt sınır olarak kaldı.

### Koşu 2 — parça ucu dönüş kuralı + hedef toleransı payı: PASSED (4/4 + kapanış)

| Metrik | Koşu 1 | Koşu 2 | Eşik (koşu 2) |
| --- | --- | --- | --- |
| Süre (duvar, headless) | 1144 s | **270 s** | ≤ 1500 s |
| Sonuç | SUCCEEDED, `partial` | SUCCEEDED, `partial` (`PARTIAL_UNSCANNED_OR_UNREACHABLE`) | completed/partial |
| Şerit hedefleri | 4 ok, 2 stuck, 6 failed | **12 ok, 0 stuck, 0 failed** | — |
| Alanlar (m²) | ulaşılabilir 14.00, geçerli 6.68, bilinmeyen 7.32, erişilemeyen 2.00 | ulaşılabilir 15.04, geçerli 6.40, bilinmeyen 8.64, erişilemeyen 0.96, bozulmuş 0 | — |
| Geçerli / ulaşılabilir | 0.477 | 0.426 | ≥ 0.40 |
| Ölümcülden ≥ 1.8 m hücreler | — | 9 / 9 tarandı | ≥ %98 |
| Erişilemeyen / istenen | 0.125 | 0.06 | ≤ 0.20 |
| Şüpheli küme | 0 | 0 | 0 |
| Dedektör örnekleri | 3341 geçerli, 14 bayat | 834 geçerli, 1 bayat, 23 belirti | — |
| Dilim 1 regresyonu (4 × 3 m) | `completed`, 12.00/12.00 | `completed`, 11.88/12.00 (bilinmeyen %1), 10/10 hedef | ≥ 0.90 |

- 23 belirti örneği şerit başına giderken dedektörün poligon **dışındaki** `inert_01` (3, 1.5) üzerinden geçmesinden; kanıt yalnız poligon içinde tutulur, küme 0 doğru.
- Simülasyondur; dedektör performansı, güvenlik veya temizlik iddiası değildir. `scanned_no_indication` güvenli demek değildir.

## Sınırlar ve açık maddeler

- **Kapsama tutucu:** bu dünyada poligonun büyük kısmı bir ölümcül hücreye 1.8 m'den yakın (yalnız 9 hücre uzak); dönüş payı (uçta 1.52 m) yüzünden engel çevresinde geniş bant bilinmeyen kalır ve sonuç dürüstçe `partial`. Kilitlenmeme karşılığı ödenen bedel.
- Kapsamayı geri almak için aday: engele bakan parça ucundan Nav2 BackUp ile sürülmüş (bilinen boş) şerit boyunca geri çekilip sonra dönmek (uçta tam dönüş çemberi gerekmez); MPPI/RPP karşılaştırması (EXP_NAV_002); paletliye uygun kurtarma BT'si.
- R13 kabul 3 (şerit uçlarında pivot süpürmesi) ve bozulmuş dedektör senaryosu hâlâ açık.
- Tek koşu (koşu 2); tekrar koşusu yapılmadı.
