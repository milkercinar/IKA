# EXP_NAV_061: Global dolgu 0.3 + GNSS başlangıç sabitlemesi (başlangıç bloğu + ölçüm eşleme düzeltmeleri)

## Deney Başlığı

**Neden:** GNSS başlangıç sabitlemesi EXP_NAV_059 ve EXP_NAV_060'ta devreye girmedi.
- 059: başlangıç bloğu ilk GLIM titremesinde kapandı.
- 060: blok 24 ölçümle kapandı, eşik 25. Sebep: ölçümler, gecikmeli GLIM pozuyla eşleşemeyip atılıyordu.
- Sonuç: konum kayması rampa kenar bantlarını büyütüyor ve 0.3 dolguyla rampa kapanıyor (EXP_NAV_058/059 teşhisi).

**Aday:** `feature/gnss-pad-061` `1822246` = EXP_NAV_060 adayı `01f4586` + `lio_map_bridge.py` eşleme düzeltmesi.
- Her GNSS ölçümü `gnss_pending` kuyruğunda bekler. Kendi zamanında ya da sonrasında bir GLIM pozu yayımlanınca, eskisi gibi 0.15 s içindeki en yakın pozla eşleşir.
- Sonraki ölçümlerle 2 s geçer ve uygun poz gelmezse ölçüm atlanır.
- Yeni birim testleri 2: 10 Hz GLIM, 0.3 s gecikme, 5 Hz ölçüm → her ölçüm kendi zamanındaki pozla eşleşiyor; susan GLIM'de ölçüm atlanıyor.
- `test_lio_map_bridge` 28/28. `rover_navigation` + `rover_survey` + `rover_hazard` 190/190. Doğrulayıcılar 6/6.
- Kontrat değişmez.

**Yanlılık riski ve önlem:**
- Ölçütler EXP_NAV_059/060 ile aynı.
- Düzeltme log olayından ve sentetik testten çıktı; ölçüt verisine bakılmadı.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-11. Mod `SIMULATION_ONLY`.

## Hipotez ve ölçütler (koşulardan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

EXP_NAV_059 ile aynı:
- **G1:** B1, B2, B4a, B4b, B7 ve eve dönüş (18): ≥ 17/18.
- **G2:** B3, B5, B6 (9): 9/9 başarısız biter.
- **G3:** çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **L1:** her batarya koşusunda konum hatası ortanca ≤ 0.20 m ve p95 ≤ 0.45 m.
- **R:** rampa sondası 12/12 ve eve dönüş.
- **G5:** `gateway_survey`, `gateway_stop` ve `gateway_detections` ×1.
- **Standart regresyon ve tekler:** EXP_NAV_058 listesi.
  - Çukur ×5: 5/5; eşikler 0.92 / 0.81 m; `c_below_cliff` ≥ 2/5.
  - Yaklaşma ×3: 3/3.
  - Dağ ×5 ≥ 4/5.
  - Eğim ×5 ≥ 4/5.
  - Tarama ×3 ≥ 2/3.
  - Konum ×3: 3/3.
  - Tekler.
  - Hendek sapma kuralıyla geçer.

**Betimleyici:** başlangıç bloğu ölçüm sayısı ve "frozen" satırları, "collision ahead", `wedge.py`.

**Erken durdurma ve karar:**
- Bir ölçütün tutması imkânsızsa kalan liste koşulmaz.
- Hepsi geçerse `1822246` `develop`'a alınır. Ardından EXP_FULL_002 ön kayda alınır.
- Bağımsız düşüşte (yalnız `wedge.py` penceresi ya da simülatör/düzenek çökmesi) bir ikinci ve son deneme yapılır.
- Adayın kusuruyla düşerse alınmaz.
- Hiçbir sonuç zemini "güvenli/temiz/mayınsız" olarak etiketlemez.

## Ortam

- Zincir: `~/ika_r18_runs/nav061/chain.sh 1822246` (`IKA-wt-lock`).
- Değerlendirme: `eval_nav061_bat.py`, `eval_nav061_reg.py`.
- Bir anda tek Gazebo.

## Sonuç (2026-12-11 11:41)

**Karar: BAŞARISIZ — alınmadı.** Zincir c1'den sonra erken durdu (11:40:34). c2 ve c3 tamamen geçse bile G1 en çok 15/18 olur.

**Batarya c1 (`1822246`):** B1, B2 ve B4a completed. B3 failed (GOAL_NOT_TRAVERSABLE), B4b failed (GOAL_NOT_REACHED), B5 failed (GOAL_NOT_REACHED), B6 failed (GOAL_OUTSIDE_MAP), B7 failed, eve dönüş "No drivable route".

- **L1 geçti:** ortanca 0.20 m, p95 0.28 m.
  - Başlangıç bloğu 43 ölçüm (eşik 25); "GNSS alignment frozen after 40 m" satırı var.
  - GNSS sabitlemesi bu dizide ilk kez devreye girdi.
- **Rampa genişliği (`drift_log3`, x −5/−7/−9) koşu sonunda:**

| Koşu | x −5 | x −7 | x −9 |
|---|---|---|---|
| 061 | 2.6 m | 2.4 m | 2.4 m |
| 059 | 1.0 m | 1.4 m | 1.6 m |
| 058 | 0.8 m | 1.2 m | 0 m |
| 056 | 1.6 m | 1.6 m | 1.6 m |

  Konum kaymasının rampa bandını büyüttüğü teşhisi doğrulandı.
- **Yeni kilit:** B4b'de (dar geçit çıkışı, tree_4 / tree_32) araç gerçek konum (−11.04, −26.06)'da 6 dakika kaldı. Konum hatası orada 0.28 m.
  - RPP "collision ahead" 444 kez; "turn zeroed" 19 kez, süpürmedeki ağaç hücresi (−11.6, −26.8).
  - `wedge.py` 0 pencere; ileri komut yok. Kilit fiziksel değil, adaydan bağımsız sayılmaz.
  - Sonraki görevler oradan çıkamadı. B5, çukur reddine varamadan GOAL_NOT_REACHED ile bitti; G2 sayımı bu yüzden yine "başarısız bitti" olarak geçerli.
  - Önceki dolgu 0.3 koşularında (056–059) B4b her seferinde tamamlanmıştı.
- **Sonraki:** probe061 (aynı aday, katman dökümü + rosbag) ile geçit kilidinin geometrisi ölçülecek.

## Tanı notu: probe061 (2026-12-11 12:03)

probe061: aynı aday `1822246`, batarya ×1, katman dökümü ve rosbag. Teşhis amaçlı; ölçüt değil.
- **Sonuç:** B1, B2, B4b ve B7 completed; eve dönüş completed. B4a "No drivable route" ile düştü.
- **B4a düşüşünün nedeni:** B3'ten sonra araç boulder_36'nın yanında (map −11.68, 6.72) dolgu 0.3'lük bölgenin içinde kaldı.
  - RPP: "Controller patience exceeded".
  - Geri gitme ve yerinde dönme: "Collision Ahead".
  - Global plan vardı ve güneye düz iniyordu; kilit aracın kendi konumunda.
- Dolgu 0.3 her koşuda başka bir dar yerde kilit üretti:
  - 056 c2: rampa ortası;
  - 057: plato ve çukur bekleme noktası;
  - 061: ağaç geçidi;
  - probe061: kaya dibi.
- Karar: dolgu 0.3 yolu bırakılıyor. GNSS düzeltmeleri dolgudan bağımsız olarak EXP_NAV_062'de, `develop` üstünde sınanıyor.
