# EXP_TERRAIN_004 — Dağlık arazi (3B yüzey): doruğa çık, geri dön

## Deney Başlığı

MVP R16 (ADR "R16 Zorlu Arazi Kapsamı"; RT-1, RT-2, RT-10). Zorlu arazi dünyasına P3 dağ eklendi (`rough_terrain.yaml` `mountain`):

- 30 × 30 m alan, tohumlu Gauss tepeleri ve bir sırt;
- kenarları zemine iniyor; köşe normalli 3B yüzey çarpışması (EXP_TERRAIN_001 kuralı);
- en yüksek 4.65 m, en dik 37.9°;
- alanın %28.7'si 20°'nin, %5.9'u 30°'nin üstünde.

Ortada düz bir doruk, çevresinde dik bir halka ve güneybatıdan yumuşak bir çıkış var. Başlangıç `mountain` (−52, −40), dağın batısında.

## Hipotez

Eşikler `rover_bringup/test/test_sim_terrain_mountain.py`'de koşudan önce sabitlendi (2026-11-25):

1. a) Doruk: manifest ızgarasında gerçek eğimi < 8° olan en yüksek hücre. `SUCCEEDED`, hedefe ≤ 0.6 m.
2. b) Başlangıca dönüş: `SUCCEEDED`, ≤ 0.6 m.
3. Bütün koşuda gerçek konumdan:
   - `base_link` hiçbir zaman gerçek eğimi > 30° olan hücrenin üstünde değil;
   - |roll|, |pitch| ≤ devrilme bekçisinin durma açısı (28°).
4. 3 tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_TERRAIN_004
- Tarih/saat: 2026-11-25
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r16-terrain-physics`
- Container image / config: `ika-r8`; `map_projection.yaml` (eğim sınırı 20°, `ground_max_slope_deg` 40), `vehicle_model.yaml` `tilt_guard`
- World/environment: `rough_terrain.sdf` (`rough_terrain_v0.1` + dağ), başlangıç `mountain`

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

Henüz geçmedi (2026-11-25 01:06–02:40, 5 deneme, sayılmadı).

- r1 (dünya v0.1, 4.65 m dağ): yamaçlar "obstacle/unknown". Ağaç örtüsü geri düşüşü aracın üstündeki yamaçları örtü sandı. Düzeltme: örtü testi eğimle sınırlı zarfla (`slope_limited_envelope`, 40°).
- r2–r3: harita temiz. Gerçek ızgara üzerinde çevrimdışı arama: doruğa 18° altı bir yolla zar zor ulaşılıyor, 15° altı yolla ulaşılamıyor (20° sınırla dar koridor).
- Dünya v0.2: dağ 0.7 ölçekli. En yüksek 3.25 m, en dik 28.6°, %11'i 20°'nin üstünde, doruğa 12° altı koridor var. Ölçüt "gerçek eğim ≤ 30°" anlamsızlaştığı için yeni dünyanın ilk koşusundan önce 22°'ye sabitlendi.
- r4–r5 (v0.2): araç 1.36–1.46 m'ye tırmandı. Gerçek eğim ≤ 18.8°, roll/pitch ≤ 18.4° (bekçi sınırının altında). Ama dönüş taraması kesildi ve `ABORTED`. Muhtemel neden eğim parkurundakiyle aynı (kenar ardı karışık noktalar ve yan eğimlerde dar koridor); incelenecek.

- Simülasyondur. Gerçek dağ arazisi yeteneği değildir; zemin sürtünmesi 1.0, gevşek zemin yok.

Deneme (2026-11-25 12:12, `9f1b3e3`, tanı dökümü, sayılmadı):

- a `ABORTED`: araç 1.59 m'ye çıktı, zirveye 9.46 m kaldı.
- Sıra:
  1. İleri harita kapısı (11.5, −1.7)'deki tek bir "obstacle" hücresinde durdu. Hücre 17°'lik temiz yamaçta, çevresi temiz.
  2. Araç yamaçta yerinde dönmeye çalıştı.
  3. ~20 s sonra GLIM koptu: `map → odom` düzeltmeleri 2 m'den 30 km'ye sıçradı ve reddedildi. İkinci hedef (58 484, −111 411)'den başladı.
- Hücre: en düşük dönüş 0.94 (gürültüyle yüzeyin altında), 1.10–1.20 bandında 71 tarama. 0.16 m fark, 0.15 m engel bandını geçiyor. 17°'de bir hücre zaten 6–9 cm yükseklik kapsıyor.
- Düzeltme adayı: geçilebilirlikte engel bandı hücre içi eğim payı kadar (tan(eğim) × hücre köşegeni) yukarıdan başlar; düz zeminde değişmez. GLIM'in yamaçta dönüşte kopması ayrı risk.

Denemeler hm1–hm3 (2026-11-25 15:22–15:50, sayılmadı):

- hm1: geçilebilirlikte engel bandı hücre içi eğim payıyla başlıyor (`span` = tan(eğim) × hücre köşegeni). Tek hücre engeli kalktı. Araç yine ~1.5 m'de durdu; GLIM baştan 0.5–0.7 m'lik düzeltmeler üretti. Aynı kodla eğim ve eşleme regresyonu geçti.
- hm2: teste tanı satırı eklendi: 10 s'de bir gerçek konum, GLIM'in kabul edilen konumu ve Nav2'nin kullandığı `map → base_link` (eşikler kullanmaz).
  - Ölçüm: GLIM tırmanışta ≤ 0.11 m (z 0.97'ye kadar), sim 43–50 s'de dağın ortasında koptu: 1.3 m → 208 m → 9e8 m.
  - Köprünün "süren düzeltmeyi kabul et" kuralı bu dağılan değerleri her 20 güncellemede bir kabul etti (güvenlik açığı).
- Düzeltmeler:
  - `lio_map_bridge`: süren düzeltme yalnız reddedilen adaylar birbirini tutuyorsa kabul (`consistent`; birim testi). Dağılan GLIM kabul edilmez, araç EKF + son iyi düzeltmeyle sürer.
  - Dünya v0.3: dağın ≥ 20° yamaçlarına 16 kaya ve 6 ağaç (tohumlu, yüzeye gömülü; birim testi). GLIM'in eşleyeceği dikey özellik. Gerçek "taşlık dağ"a da daha yakın.
- hm3: GLIM 1.5 m'ye kadar ≤ 0.03 m. Asıl sorun ortaya çıktı:
  - Planlayıcı ≤ 12°'lik koridoru değil, 18°'lik yamacı doğrudan seçti (doğrusal eğim maliyetinde 18° ≈ 12°'nin 1.5 katı).
  - Yamaçta dönüş taraması komşu geçilmez hücrelere değdi.
  - Dönmeye çalışırken araç 16 cm aşağı kaydı, GLIM ancak o zaman bozuldu (0.2 → 12 m). Bu kez kabul edilen düzeltmeler kendi içinde tutarlıydı.
- hm4 düzeltmesi: 12°'nin (`slope_comfort_deg`) üstünde eğim maliyetine sınıra doğru +0.5'e kadar ek. 15° → 56/99, 18° → 82/99.
- hm4: eğim regresyonu geçti. Planlayıcı yine doğrudan yamacı seçti. Araç dönmeye çalışırken 0.5 m aşağı kaydı (z 1.54 → 1.06); GLIM ancak o zaman bozuldu.
- Çevrimdışı rota analizi (gerçek yükseklik ızgarası):
  - ≤ 12°'lik koridor dağın güneyinden dolanıyor, ~26 m;
  - doğrudan yol ~18 m ve 15–18°'lik yamaçtan geçiyor.
  Koridor başlangıçtan tepelerin arkasında kalıyor (bilinmeyen, en pahalı); planlayıcının doğrudan yolu seçmesi bu yüzden beklenen keşif davranışı.
- hm4'teki dönüş engeli yeni yerleştirilen bir kayaydı (≥ 20° hücrede ama doğrudan yolun 1 m yanında). Kural sıkılaştırıldı: özellik yalnız 1 m çevresindeki her hücre ≥ 18° ise (6 kaya, 12 ağaç; birim testi).
- hm5: GLIM 1.5 m'ye kadar ≤ 0.13 m. Araç yine aynı yerde (z ~1.5, 18–19° yamaç) durdu. Dönüş taramasındaki geçilmez hücreler bu kez > 20° eğim hücreleri (~1.4 m). Araç dönmeye çalıştıkça kaydı; GLIM 3–8 m saptı.
- Durum: zirveye ulaşılamadı.
- Kalan çözüm adayları:
  - dik yamaçta yerinde dönmek yerine yay çizerek dönmek (RPP `use_rotate_to_heading`; düz alanda şerit dönüşlerini etkiler, ayrı deneme ister);
  - dönüş kapısında yalnız eğimden geçilmez olan hücreleri ayırmak (gövde köşesi dik hücrenin üstünden geçerse çarpışma olmaz; sözleşmede tek 100 değeri var, ADR ister);
  - GLIM'in yamaçta kaymaya dayanıklılığı.

Denemeler hm6–hm9 (2026-11-25 21:00–22:30, sayılmadı):

- hm6 (grid + tarama dökümü, `R16_DUMP_DIR`): hedef sonunda yerel maliyet haritası temiz; 1.2 m içinde tarama noktası yok.
  - Araç (map 11.6, −2.4) bir cepte: 0.2–0.6 m kuzeydoğusunda harita > 20° (geçilmez) bant.
  - Gerçek eğimle karşılaştırma: bant gerçekten 19–21°. Birkaç hücre ~0.5–1° fazla okunuyor; dönüşü kesenler bunlar (0.7 m'de, gerçek 19.2–19.6°).
  - Harita doğru; NavFn aracı nokta gibi planlayıp dönemeyeceği cebe sokuyor.
- hm7: BT geri çekilmesi 0.3 → 1.0 m (0.1 m/s). Geri kapısı önce "mapped obstacle behind", sonra GLIM kayınca "unobserved ground behind" ile engelledi.
  - Araç kaydıkça GLIM 0.6 → 11.8 m saptı; bu kez birbirini tutan adımlarla, tutarlılık kuralı kabul etti.
- hm8: köprüye fiziksel olabilirlik kapısı eklendi (`plausible`): büyük süren düzeltme ≤ 0.5 m + 0.5 × kabulden beri EKF'nin gittiği yol. Birim testi; LiDAR kaybı yine geçti.
  - **Araç ilk kez cepten geri çekildi ve güney rotayı keşfetti** (map 4.4, −7.9 → 14.7, −11.2).
  - Ama GLIM ~100 s'de, yamaçta dönüp geri giderken bozuldu ve düzelmedi. EKF ile hata yavaş 3 m'ye çıktı. 8 m yol sonra yanlış bir 4.5 m düzeltme olabilirlik sınırını geçti (hata 8–20 m).
- GLIM'in kırpma kutusu gövdeye bağlı: gövde düzleminin 0.225 m altını atıyor. Yamaçta geriye eğri yamaç ve az ağaç kalıyor; batı yamacında ve güney rotada özellik yok. Hata sıçramıyor, yavaş büyüyor (0.04 → 0.29 → 0.64 → 1.26 m): özellik azlığından kayma.
- hm9: dağın düz eteğine 20 ağaç (yükseklik < 0.15 m, eğim < 8°, birbirinden 2.5 m, başlangıçtan ≥ 3 m; birim testi).
- hm9 (etek ağaçlarıyla):
  - GLIM kopmadı ama kritik anda ~1.4 m kaydı ve öyle kaldı.
  - b (dönüş) ilk kez `SUCCEEDED`; gerçek konuma göre 1.71 m (eşik 0.6).
  - a 1500 s sonra iptal: araç aynı dik bölgede (map ~10.8, −0.8) 20 dk denedi.
- hm10 (deneme: Hybrid-A*, Dubins, ayak izi her yönde denetleniyor): araç daha geniş keşfetti (aşağı indi, kuzeyi denedi) ama zirveye ulaşmadı; manevralarda GLIM yine 0.8 → 5.6 m kaydı. Planlayıcı NavFn'e geri alındı (tek değişken).
- Sonda `test_glim_turn.py` (kaydedilmedi): yamaçta (dünya −41.5, −44.0; 16°) dur 30 s, yerinde dön 40 s, dur 20 s.
  - GLIM hatası 0.02–0.05 m, yön ≤ 0.9°.
  - IMU ivme sıçramaları 16–18 m/s² (9.8'e karşı), dönüş denemesinden sonra durağanken de: palet teması titreşimi (simülasyon).
  - Dönüş yine kapıyla kesildi (0.6 m'de geçilmez hücre). 1.5 m içindeki ızgara eğimi < 18.8°; harita ~1° fazla okuyor ya da üçgen yüzler ızgaradan dik.
- Hipotez: GLIM yalnız hareket + titreşimli IMU + az özellik birleşince kayıyor; IMU ivme gürültüsü 0.05 m/s² çok güvenli. hm11: `imu_acc_noise` 0.5.
- hm11 (NavFn + `imu_acc_noise` 0.5):
  - **GLIM yamaçtaki 300 s'lik uğraşta ≤ 0.46 m** (önce 1.4–20 m).
  - b `SUCCEEDED`, gerçek konuma göre 0.70 m (eşik 0.6, kıl payı).
  - a 1500 s'de iptal: araç aynı cepte (map 10–11.3, −1.5…−3) denedi.
  - EKF z sabit tutulduğu için `map → base_link` z ~1 m yüksek (palet kayması). Harita tutarlılığını zemin teması düzeltmesi sağlıyor.
- hm12: aynı IMU ayarıyla Hybrid-A*.
- hm12 (Hybrid-A* + IMU 0.5): yine aynı bölgede 20 dk; GLIM 0.4–0.8 m. NavFn'den iyi değil; NavFn'e dönüldü.
- hm13 (NavFn + IMU 0.5 + eğim geçilmezliğinde histerezis 1.5°: hücre 20°'de geçilmez olur, 18.5°'nin altına inince temizlenir):
  - Sonuç değişmedi: a 1500 s'de iptal, b `SUCCEEDED` 0.69 m.
  - GLIM 0.2–0.4 m.
  - **Takılma sırasında hiç uyarı yok** ("collision ahead" yok, kapı durdurması yok, plan hatası yok). Kontrolcü ileri sürüyor, araç ilerlemiyor: gerçek z 0.8–1.2 m arasında gidip geliyor, EKF z 2.0 m (gerçek 0.9).
  - Yani **palet kayması**: araç bu yamaçta tutunamıyor, geri kayıyor. EXP_TERRAIN_001'de aynı palet kutu rampada 30°'ye çıkıyordu; fark ya mesh yüzeyi ya eğim + yan yatma birleşimi. Ölçülüyor (tırmanma sondası, 12° / 16° / 18.5°).
- Tırmanma sondası `test_climb.py` (kaydedilmedi; doğrudan yukarı 0.3 m/s, 25 s; tekerlek odometrisi toplamı sondada çalışmadı):
  - 12°: 4.04 m, +0.68 m;
  - 16°: 4.17 m, +0.88 m (kayma farkı yok);
  - 18.5°: ileri harita kapısı durdurdu.
  Düz tırmanış 16°'de temiz. Takılma 18–19°'lik yamaçta eğri yolda dönerken (yanal kayma).
- Karar: geçilmez eğim yer tutucusu **20° → 18°** (`max_slope_deg`; Oğuzhan "ileride farklılık olursa değiştiririz eğim ayarını"); sınıra yakın ek maliyet 0.5 → 0.3 (15° yine ~57/99).
  - Test eşikleri değişmedi: dağ 22°, eğim c 25° şeridi.
- hm14 (18°):
  - **araç 2.40 m'ye çıktı** (en yüksek; zirve 3.25 m), gövde altı gerçek eğim ≤ 16.2°;
  - eğim regresyonu geçti;
  - a 331 s sonra `ABORTED`: (map 14.6, −3.0)'te 74 kez "collision ahead", dönüş ve geri çekilme başarısız. GLIM o arada 0.5 m kaydı; b 1.24 m'de bitti.
- hm15 (A/B, yalnız konteyner kopyasında): iki maliyet haritasında 2B tarama engel katmanı kapalı.
  - Sonuç: tarama katmanı kapalıyken de 201 kez "collision ahead" (en yüksek z 2.64 m). **2B dilim hipotezi çürütüldü.**
  - Neden: RPP aracın 1.5 × 0.77 m ayak izini yol boyunca denetliyor. NavFn ise yalnız merkezi iç yarıçap (~0.4 m) kadar geçilmez hücreden uzak tutuyor. Eğri yolda ayak izinin önü geçilmez eğim hücrelerinin üstüne taşıyor. Planlayıcı ile kontrolcü farklı biçimleri denetliyor.
- hm16: Hybrid-A* (ayak izi her yönde) + 18° + IMU 0.5.
- hm16 (Hybrid-A* + 18°): en yüksek 1.93 m, 151 kez "collision ahead". Daha iyi değil; NavFn'e dönüldü.
  - Açıklama: RPP, şu anki pozdan havuç noktasına (~1.5 s ileri) bir yay öngörüp ayak izini o yay boyunca denetliyor. Eğri yolda yay köşeyi kesip yolun yanındaki geçilmez hücrelere değiyor. Plan bu hücrelere çok yakın.
- hm17 (NavFn + global şişirme 1.0 → 1.5 m, azalma 3.0 → 1.5; yerel harita aynı):
  - **"collision ahead" 0.** Araç map (17.7, −4.7)'ye, 2.63 m'ye çıktı (zirveye ~7 m).
  - Sonra planlayıcı "failed to create plan": zirveye yol bulamadı. GLIM hatası yavaş 1 m'ye çıktı.
- Çevrimdışı: gerçek arazide başlangıç–zirve bağlı (16° sınır ve 1 m pay ile bile, güney koridoru). "Yol yok" haritadan geliyor. Şüphe: eğim histerezisi; bir kez > 18° okunan hücre 16.5°'nin altına inmeden temizlenmiyor ve geçitler kalıcı kapanabiliyor.
- hm18: aynı kod, bütün dökümlerle.
- hm18 (dökümlerle): harita genel olarak sağlam; zirve (G) düşük maliyetli alanda, batısında geniş geçilmez yamaç bandı, güneyden geçilebilir hücreler var.
  - Bağlantı denetimi: 0.2 m payla bağlı; **0.4 m payla zirve hedef hücresinin kendisi kapanıyor**. Zirvenin 1 m çevresinde O/S/P hücreleri var; en düşük dönüşleri 3.26–3.42 m, gerçek tepeden (map z ≈ 3.13) yüksek. Aşağıdan sıyırarak görülen tepenin görüş hataları.
  - NavFn'in 0.5 m toleransı içinde aracın iç yarıçap payını taşıyan boş hücre kalmıyor: "failed to create plan".
- hm19:
  - planlayıcı toleransı 0.5 → 1.0 m (en yakın boş hücreye yol; hedef denetimi yine hedefe göre; yakın görüş haritayı düzeltir);
  - eğim histerezisi kapalı (hm13'te kazanç yoktu, hm18'de zirvedeki hataları yapışkan tutuyordu).
- hm19 (tolerans 1.0 m, histerezis yok):
  - plan hatası 0. Araç zirvenin güney-doğusuna yaklaştı (map 25.6, −5.2), en yüksek 2.59 m.
  - Ama **GLIM erken kaydı**: sim 60–78 s'de zirve kubbesine doğudan yaklaşırken 1.4 m, sonra 7 m. "collision ahead" 207; a `ABORTED`.
  - GLIM güvenilirliği koşudan koşuya çok değişiyor: hm11/hm13 ≤ 0.4 m, hm19 7 m. Kaydığı yer yüksekte: etek ağaçları aşağıda kalıyor, kubbe üstü özelliksiz.
- hm20: kubbe üstüne 5 kaya (yükseklik ≥ %55, eğim < 14°, zirveden ≥ 3 m; birim testi), zirveye 4.6–7.8 m.
- hm20 (kubbe kayaları):
  - en yüksek 2.41 m; GLIM 0.3–1.7 m;
  - 13 plan hatası, 76 "collision ahead";
  - sıkışma yine map (17, −5)'te.
  Plan hatası anındaki geçilebilirlik haritası açık: zirve geniş "3" bölgesinde, sürülmüş alana bağlı. Neden haritada değil.
- hm21: global maliyet haritasında 2B tarama katmanı yok (yerel harita, Collision Monitor ve ön kapı taramayı korur).
  - "collision ahead" 0; plan hatası 26.
  - GLIM yine (17–18, −4.5)'te 1–2 m kaydı; o hatayla harita tutarsızlaşıyor.
- Açıklama: GLIM kırpması gövde düzleminin 0.225 m altını atıyor. **Dışbükey** kubbe üstünde öndeki zemin düzlemin altına düşüyor, hepsi kırpılıyor. Geriye yalnız yukarı çıkanlar kalıyor; yarı gömülü 0.5–0.8 m kayalar banda ancak giriyor. İçbükey vadide çok zemin düzlemin üstünde kalıyor; bu yüzden aşağıda GLIM sağlamdı.
- hm22: kubbe üstünde 4 ağaç (2.5–5 m) + 2 kaya.
- hm22 (kubbe ağaçları): aynı bölge, aynı belirti. En yüksek 2.51 m, GLIM ~1 m, 14 plan hatası, 140 "collision ahead".
- Gece değerlendirmesi (hm1–hm22):
  - araç 1.5 m'den tutarlı ~2.5 m'ye çıkıyor (zirve 3.25 m);
  - GLIM sapması kaçaklardan (9e8 m) ~1 m'ye indi.
  - Kalan son 7 m için büyük olasılıkla arazi yönelimli bir GLIM kırpması gerekiyor (gövde düzlemi yerine yerel zemine göre). Ayrı bir tasarım işi.
  - Genel iyileştirmeler (köprü olabilirlik kapısı, IMU 0.5, 18°, maliyet haritası ve kurtarma ayarları) düz alan regresyonuna giriyor.

Gece regresyonu (2026-11-26 01:46–06:56, `feature/r16-slopes-wip` gece iyileştirmeleri, IMU 0.5):

- Eğim 3/3. Negatif engel 3/3; tehlikeye en yakın mesafe artık 1.28–1.46 m (önce ~1.0–1.25). LiDAR kaybı 3/3.
- Tam kabul 20/21: yalnız `test_sim_mapping` düştü.
- **Düz eşleme 2/3** (recall 0.821 / 0.786 / 0.821; tam koşuda 0.786); v0.2 kodunda 0.821–0.857. Konum hatası 0.007 m; kaçanlar sınırdaki küçük kayalar.
- A/B (yalnız `imu_acc_noise` 0.05'e geri): eşleme **0.857 / 0.857 / 0.857**. IMU ayarı düz alanda bir sınır kayasını kaybettiriyor; dağda GLIM'i belirgin iyileştiriyordu. Ara değer 0.2 deneniyor (eşleme ×3 + dağ).
- IMU 0.2: eşleme 0.750 / 0.786 / 0.857 (kararsız); dağda GLIM zirveye yakın yine ~1.4 m.
- Karar: `imu_acc_noise` **0.05'te kalır** (yalnız o düz alanda kararlı 0.857). Dağdaki faydası zirveye götürmüyordu; zirve sorunu kırpma tasarımı ister. Gece iyileştirmelerinin geri kalanı IMU 0.05 ile yeniden doğrulanıyor.

Zemin seyreltme deneyi (2026-11-26 öğleden sonra, `feature/r16-slopes-wip`):

- `glim_ground_thinning.py` (deney, `lio_mapping.launch.py glim_ground:=thin` ya da `IKA_GLIM_GROUND=thin`):
  - gövde düzlemi kırpması yerine yerel araziye göre zemin seyreltme: 0.5 m hücrenin en alçak noktasının 0.225 m üstüne kadar her 10 noktadan 1'i; bandın üstü tamamen;
  - GLIM iç konudan okuyor (`/glim_ros/points_thinned`); birim testi `thin_ground` (tümsek kubbe: zeminin ~%10'u kalıyor, gövde tamamen).
  - 3×3 hücre minimumu ilk denemede yanlıştı: 1.5 m'de 18°'lik eğim bandı aşıyor. Hücrenin kendisine geçildi.
- hm24 (seyreltme + WIP gece ayarları):
  - **GLIM baştan sona ≤ 0.11 m**; kırpmayla aynı noktada 1–2 m sapıyordu.
  - Araç yine map (17, −4.3)'te, 2.3 m'de takıldı. Plan hatası 0. "collision ahead" 173, kontrolcü sabrı 28 kez doldu; a ve b `ABORTED`.
- hm25: A/B, yerel maliyet haritasında da 2B tarama katmanı kapalı (yalnız konteyner kopyası).
- hm25 (yerel tarama katmanı da kapalı): yine 163 kez "collision ahead". Tarama değil.
- hm26 (dökümler): takılma anında aracın çevresi temiz (maliyet 2–3); en yakın geçilmez lekeler 2 m'de (kubbe ağaçları). Hedef sonunda yerel maliyet haritasında 0 geçilmez hücre; engeller geçici.
- hm27 (döküme araç pozu eklendi; yalnız tanı): önündeki 0.9–2.0 m'de geçilmez hücreler: engel bandı 484, basamak 95, `/mapping/map` engeli 79, gölge 0.
  - Örnek hücre: en düşük 1.70; dönüşler 1.75–2.05 arasına yayılmış. Gerçek yüzey ~1.9–2.0; alçak dönüşler başka yükseklikte yerleşmiş eski taramalar. Zemin teması düzeltmesi o anda −0.55 m: EKF yüksekliği palet kaymasıyla hızla kayıyor, düzeltme arkasından geliyor.
- Kök neden yüksekliğin kendisi. Seyreltmeyle zemin GLIM'de kaldığı için GLIM z'si artık kısıtlı olmalı. hm28: seyreltme + GLIM z izleyicisi (5 s), yalnız konteyner kopyası.
- hm28 (seyreltme + GLIM z izleme 5 s):
  - harita yüksekliği gerçeği izliyor; zemin teması düzeltmesi ≤ 0.2 m (önce −0.55);
  - GLIM ≤ 0.06 m;
  - **araç 2.69 m'ye, zirveye 5.4 m'ye** geldi (en iyi).
  - Takıldığı yer map (16.8, −2.4), kubbedeki iki ağacın arasında.
  - Sıra: kuzeydoğuya iyi gidiyor (yön 10° → 109°), sonra birden −166°'ye dönüyor (kurtarma "spin"i, 90° sola). O andan sonra 1.2 m önünde ağaç var ve "collision ahead" hep onun için.
- hm29: global plan (`/plan`) dökümle kaydediliyor; neden kuzeydoğuya dönülmediğini görmek için.
- hm29 (plan dökümü):
  - global plan doğru: (17, −4.4)'ten kuzeye (17.1, −1.0), sonra kuzeydoğuya zirveye (19.8, 1.4); ağaçlar yolun 1.6–1.9 m yanında.
  - Araç yolun başında yerinde dönüp duruyor (yön 30° → 63° → 114° → −120° → 158° …).
  - Her seferinde yakınında birkaç geçici engel hücresi var. Zemin teması düzeltmesi büyüyor (−0.19 → −0.43); yükseklik hâlâ kayıyor.
  - Neden: GLIM z izleyicisi dönüşte donuyor (> 0.2 rad/s + 2 s). Araç hemen hep döndüğü için izleyici hemen hep donuk.
- hm30: izleyici 2 s, dönüşte donma yok (yalnız konteyner kopyası). Seyreltmeyle GLIM z'sinin dönüşte oynamaması bekleniyor.
- hm30 (seyreltme + GLIM z izleyicisi 2 s, dönüşte donma yok):
  - **a `SUCCEEDED`: araç ilk kez zirveye ulaştı**, hedefe 0.35 m, z 3.36. GLIM yol boyunca ≤ 0.07 m.
  - b `ABORTED`: iniş temiz (z 0.19'a kadar GLIM ≤ 0.41 m). Ama başlangıç yakınındaki düz etekte (map 2.8, −1.6) GLIM birden 3.26 m sıçradı; planlayıcı başlangıca yol bulamadı; gerçek konuma göre 2.98 m'de kaldı.
  - Seyreltme düz zeminde de çalışmalı: zemin biraz kaldığı için EXP_SLAM_003'teki yön bastırması geri gelebilir ya da benzer ağaçlar arasında yanlış döngü kapanışı olabilir. Önce düz alan testleri.
- Düz alan, seyreltme + izleyiciyle (yalnız konteyner, WIP ayarlarıyla), tek koşu:
  - `test_sim_localization` OK (0.006 m);
  - `test_sim_mapping` ×2 OK (recall 1.000; 0.007 / 0.008 m);
  - `test_sim_navigation` OK (0.01 m);
  - `test_sim_survey_localization` OK.
- hm30 dönüşündeki 3 m: GLIM değil, **köprü reddetti**. Hızlı inişte palet kayması gereken düzeltmeyi sürekli kaydırdı (1.45 m, sonra 0.5–0.78 m). "Adaylar birbirini tutmalı" kuralı hiçbirini kabul etmedi; araç EKF ile 3 m hataya sürdü.
  - Düzeltme: tutarlılık yalnız yönde (EKF yönü IMU'dan; kayma yönü bükmez); öteleme olabilirlik kuralıyla (yol başına 0.5 m). Birim testi.
- Seyreltme açıkken GLIM z izleyicisi launch'tan açılıyor (2 s, dönüşte de).
- hm31–hm32: iki tekrar.
- hm31–hm32 (seyreltme + izleyici + yön tutarlılığı):
  - **a iki koşuda da `SUCCEEDED`** (hedefe 0.30 m, z 3.36). Zirve tekrarlanabiliyor.
  - hm31 b `SUCCEEDED` ama gerçek konuma göre 1.54 m: iniş biter bitmez düz etekte (map 0.2, −4.3) GLIM kendisi 4.2 → 8.2 m saptı; köprü reddetti ama araç 1.8 m hatadaydı.
  - hm32 b 1500 s'de iptal: araç başlangıca 0.55 m'de duruyor, GLIM tahmini dururken 0.08–0.47 m arasında oynuyor; hedef denetimi tutmuyor.
  - Şüphe: GLIM global haritası (`/glim_ros/pose` global düzeltmeleri içeriyor). Başlangıca dönünce ilk alt haritalarla "örtük döngü" kuruyor (100 m'ye kadar, %20 örtüşme yeterli). Seyreltmeyle alt haritalarda biraz zemin var; düz zemin her yerde benzer, zayıf yanlış döngüler kolaylaşıyor.
- hm33–hm34: `min_implicit_loop_overlap` 0.2 → 0.5 (yalnız konteyner).
- hm33–hm34 (örtüşme 0.5):
  - a iki koşuda `SUCCEEDED` (0.21 / 0.36 m);
  - b `SUCCEEDED` ama gerçek konuma göre 0.68 / 0.64 m (eşik 0.6);
  - diğer bütün ölçütler geçti (gövde altı eğim ≤ 16°, devrilme yok).
  hm34'te köprü hiç reddetmedi; kalan ~0.5–0.7 m, GLIM'in ~60 m'lik dağ turundaki kendi sapması (~%1). Başlangıca dönünce döngü kapanışı düzeltmeli; 0.5 bunu kısıtlamış olabilir.
- hm35–hm36: örtüşme 0.35, döngü mesafesi 100 → 30 m (yalnız konteyner).
- hm35–hm36 (örtüşme 0.35, mesafe 30 m):
  - a yine `SUCCEEDED` (0.35 / 0.36 m);
  - b gerçek konuma göre 2.84 / 9.84 m: dağ eteğinde düz zemine inince GLIM 4–10 m sıçradı.
  Kırpma modundaki dönüşler (hm11–13) bu noktada sorunsuzdu (0.69–0.70 m). Sorunu seyreltme yaratıyor: "her 10 noktadan 1" yakın zemini hâlâ baskın bırakıyor (LiDAR yakın zemini çok sık örnekliyor); düz zeminde EXP_SLAM_003'teki yön bastırması geri geliyor.
- Değişiklik: alana göre seyreltme, her 0.5 m zemin hücresinden yalnız en alçak nokta (`keep_every` 0, varsayılan). Birim testi: yoğun yakın ve seyrek uzak zemin aynı hücre sayısına iniyor; direk tamamen kalıyor.
- Döngü ayarları özgün değerlerine döndü (0.2 / 100 m). hm37–hm38.
- hm37–hm38 (hücre başına 1, 0.5 m):
  - a hızlı `SUCCEEDED` (136–142 s; 0.24 / 0.29 m);
  - b `ABORTED`: zirveden inişe başlarken GLIM 0.4 → 1.1 m kaydı, araç map (17, −3.8)'te takıldı.
  Kubbede zemin az kalıyor.
  İki uç: "10'da 1" düzde yakın zemini baskın bırakıyor (etekte sıçrama); "0.5 m'de 1" kubbede az zemin bırakıyor (inişte kayma).
- hm39–hm40: ara yol, 0.25 m'de 1 (`keep_cell_m`; zemin tahmini 0.5 m'de kalıyor). Birim testi.
- **hm39–hm40 (0.25 m'de 1): EXP_TERRAIN_004 ilk kez iki kez arka arkaya geçti.**
  - hm39: a 0.31 m, b 0.41 m;
  - hm40: a 0.32 m, b 0.13 m.
  GLIM yol boyunca çoğunlukla ≤ 0.3 m (etekte bir an 0.92 m, sonra düzeldi).
- `sim-v0.3` aday yapılandırması (`7ac86d5`, WIP dalı):
  - seyreltme varsayılan (`glim_ground` thin, `keep_cell_m` 0.25) + GLIM z izleyicisi;
  - köprüde yön tutarlılığı + olabilirlik;
  - 18° sınır, ek maliyet 0.3, global şişirme 1.5 m, tolerans 1 m, global tarama katmanı yok, geri çekilme 1 m;
  - IMU 0.05; dünya v0.4.
  Dağ testi `terrain` paketinde. Sayılan doğrulama başlıyor.

`sim-v0.3` aday doğrulaması (`7ac86d5`, 2026-11-26 14:12–~18:30; bilgisayar kapandı, kayıtlar konteynerden kurtarıldı):

- Dağ ×3: a hep `SUCCEEDED` (0.32–0.36 m), **b 0.61 / 1.03 / 3.64 m (0/3)**. hm39/hm40'taki iki geçiş şanslıymış; dönüşte konum güvenilir değil.
- Eğim 2/3: bir koşu yine başlangıçta takıldı (gece ayarlarındaki gibi).
- Negatif 3/3; eşleme 3/3 (recall 1.000).
- LiDAR kaybı 2/3: biri kayıpta 0.52 m ilerledi (sınır 0.5).
- Tam kabul (kapanmadan önce): düz alan 9/9; **tarama paketi düştü**.
  - `test_sim_survey`: pillar `partial`, box-small 2400 s'de bitmedi.
  - `test_sim_survey_faults` ve `test_sim_survey_localization`: simülasyon başlamadı + `controller_server` −6; sistem sorunu (kapanış öncesi) olabilir.
  - `test_sim_survey_lidar`: kayıpta geçerli artış 0.28 m² (sınır 0.05).
- Karar: aday reddedildi. Gece eklenen planlama ayarları (18°, global şişirme 1.5 m, tolerans 1 m, global tarama katmanı yok, geri çekilme 1 m) v0.2 değerlerine döndü. Konum değişiklikleri (seyreltme, z izleme, köprü yön tutarlılığı + olabilirlik) kalıyor. Yeniden ölçülüyor.
- v0.2 planlama ayarları + yeni konum (seyreltme, z izleme, köprü), 2026-11-28 akşam:
  - dağ ×2: a `ABORTED` (zirveye 5.6 / 8.8 m). Gece planlama ayarları dağda gerçekten işe yarıyordu.
  - Eğim geçti (başlangıç takılması yok).
  - **Tarama: box-large 2400 s'de bitmedi** (v0.2 planlama ayarlarıyla bile). Şerit 2–4 "no piece fits"; şüpheli tehlike bölgesi 7.52 m büyüdü; 17 sonda hedefi ~100 s'şer.
  - Tarama gerilemesi konum değişikliğinden. Tek değişken: seyreltme açık, z izleyici kapalı (wsv2).
- wsv2 (seyreltme açık, z izleyici kapalı): tarama **geçti** (pillar, box-small, box-large dahil).
- Eski kayıtlarla karşılaştırma: box-large'daki "şeritlere sığmama" ve "bölge ~7.5 m büyüdü" olayları v0.2 kodunda da var. O düzen v0.2'de de süre sınırına yakın (1915–2144 s, sınır 2400 s). Sonda sayısı bölgenin ne zaman büyüdüğüne göre 17–34 arasında değişiyor. wsv1'deki aşım izleyiciden değil, bu oynaklıktan. Gece ayarlarındaki "pillar `partial`" ise gerçek bir gerileme.
- Değişiklik: genel global şişirme yerine **yalnız eğimden geçilmez hücrelerin çevresine maliyet halesi** (`steep_halo_m` 0.8, `steep_halo_cost` 0.9: yanında 89/99, 0.8 m'de 44/99). Kutu ve direkler etkilenmez. Planlama ayarları v0.2.
- x1–x2: dağ ×2 (hale + seyreltme + izleyici).
- x1–x2 (hale + 20°): a `ABORTED` / 1500 s'de iptal. Araç yine yamaç cebinde (map 12.6, −2.2), 184 kez "collision ahead". Hale tek başına yetmiyor. Belirleyici olan büyük olasılıkla 18° sınırı: 20°'de 18–19°'lik doğrudan yamaç "geçilebilir" sayılıp cebe giriliyor; 18°'de yamaç geçilmez olup baştan dolaşılıyor.
- y1–y2 / ys1–ys2: hale + 18° (öteki planlama ayarları v0.2); dağ ×2, eğim ×2.
- y1–y2 (hale + 18°, öteki planlama ayarları v0.2): **a iki koşuda `SUCCEEDED`** (0.30 / 0.26 m). Eğim ×2 geçti (başlangıç takılması yok).
  - b: y1 1.62 m (düz eteğe inince GLIM 1.9 → 6.1 m sıçradı; köprü reddetti, EKF ile 1.38 m kaldı); y2 inişte GLIM 0.4 → 0.8 m kaydı, araç 1.92 m'de takıldı.
  - Etekte sıçrama aynı noktada tekrarlıyor (hm30, hm31, hm35, hm36, y1).
  - Açıklama adayı: GLIM global haritası döngüyü alt haritaların **örtüşme oranıyla** kabul ediyor. Seyreltmede alt haritalarda zemin var; düz zemin her yerde örtüştüğü için oran yüksek çıkıyor ve başlangıç alt haritalarıyla yanlış döngü kuruluyor. Kırpmada oran ağaç ve kayayla ölçülüyordu.
- z1–z2: döngü örtüşmesi 0.5 (yalnız konteyner).
- z1–z2 (örtüşme 0.5): a iki koşuda `SUCCEEDED` (0.34 / 0.31 m). b 13.27 / 0.77 m.
  - z1: etekte GLIM 1.2 → 13 m (yine aynı nokta).
  - z2: inişte 0.3 m'den eteğe gelince 1.1 m.
  Örtüşme eşiği tek başına çözmüyor.
- Durum (2026-11-29 06:30): **zirve güvenilir** (hale + 18° + seyreltme + izleyici: son 6 koşu 6/6, 0.26–0.34 m); eğim 2/2; düz tarama geçiyor (izleyici kapalı koşuda). **Dönüş geçmiyor:** dağdan düz eteğe inişte GLIM sapıyor ya da sıçrıyor.
- Sonraki adım (planlı):
  1. GLIM'in global haritası ve döngü kapanışı ayrı ölçülecek: `/glim_ros/pose` ile yalnız odometri pozu (`/glim_ros/odom`) karşılaştırılıyor; sıçrama global düzeltmeden mi, odometriden mi?
  2. Global düzeltme ise: döngü adaylarını zemin dışı noktalarla değerlendirmek (seyreltilmiş zemini global haritaya vermemek) ya da köprünün yalnız odometri + uzun pencereli döngü düzeltmesi alması.
  3. Odometriyse: eteğe geçişteki eğim değişiminde IMU sıçraması ve zemin oranı.

Ekranlı koşular ve GLIM ayrımı (2026-11-29 11:40–, yeni test konteyneri `ika-gui-test`: GPU, X11, ağsız, `cyclonedds.xml`, `ROS_DOMAIN_ID` 58; `IKA_SIM_GUI=1` testi ekranlı açar):

- `ika-sim-gui` açılışta kendiliğinden ana dal kodunu kopyalayıp RViz'li demo başlatıyordu (paralel Gazebo); kullanılmadı. Yeni konteynerin ilk açılışında CycloneDDS ayarı yoktu ("Failed to find a free participant index"); `ika-r8` ile aynı ayarla düzeldi.
- Teste tanı eklendi: GLIM global pozu (`/glim_ros/pose`) ile odometri pozu (`/glim_ros/odom`) farkı ve yaklaşık yalnız odometri hatası.
- g2: **EXP_TERRAIN_004 geçti** (a 0.29 m, b 0.60 m). Global ile odometri farkı çıkışta 0.00–0.03 m, inişte 0.30–0.46 m, etekte 1.75 → 3.85 m.
- g3:
  - inişte (sim 131–144 s) yalnız odometri gerçeğe 0.00–0.04 m, global poz 0.30 m: **global düzeltme inişte zarar veriyor**;
  - etekte (map 3.0, −2.5) odometri de ~3.3 m sıçradı (global–odom farkı yalnız 0.31 m);
  - b `ABORTED` 3.88 m.
- Köprüye `glim_pose_source` (global | odom) parametresi; seyreltme modunda `IKA_GLIM_POSE_SOURCE` ile seçiliyor (varsayılan global). g4: odom.
- g4 (odometri kaynağı): **geçti** (a 0.31 m, b 0.16 m); kabul edilen poz yol boyunca ≤ 0.09 m, global poz aynı anda 0.35–0.49 m. Odometri kaynağı seyreltme modunda varsayılan yapıldı.
- g5–g6: b 2.14 / 2.39 m. Etekte (map x 3.5 → 1, araç batıya dönerken) **GLIM odometrisi** ~7 s'de 4–7 m ve 12–16° kaçtı. Köprü büyük adımları reddetti, ama güncelleme başına 0.5 m sınırı (10 Hz'de 5 m/s) kaçışın küçük adımlarla girmesine izin verdi.
- Köprüye güncelleme başına hız sınırı: öteleme ≤ `correction_rate_base_m` + `correction_rate_per_m` × o arada EKF'nin gittiği yol; yön ≤ `correction_rate_yaw_rad` (0.02).
  - g7–g8 (0.1 + 0.5 × yol): b 0.63 / 1.06 m. İyileşti ama 1.2 m/s hâlâ gevşek.
  - g9–g10: 0.02 + 0.25 × yol (~0.3 m/s); odometri kaynağında gerçek düzeltme güncelleme başına milimetre.
  - g9: **geçti** (a 0.29, b 0.21 m; en büyük konum hatası 0.34 m). g10: b 0.64 m (eşik 0.6; en büyük 1.70 m).
  - Sıkı sınır kaçışı büyük ölçüde durduruyor. Kalan sapma, kaçış sırasında araç EKF ile giderken birikiyor.
- Durum (2026-11-29 12:40), ekranlı dağ koşularının toplamı:
  - zirve 10/10;
  - dönüş geçen: g2, g4, g9 (3/10; son yapılandırmayla 1/2).
- Sonraki adım: GLIM odometrisinin etekte neden kaçtığı. Araç düz zemine varıp batıya dönerken oluyor. Adaylar: eğim geçişindeki IMU sıçraması; yakın etek ağacı ve seyreltilmiş zemin; dönüş sırasında yön bozulması.
- Düz alan kontrolü (odometri kaynağı + sıkı hız sınırı, `ika-gui-test`, tek koşu):
  - `test_sim_localization` OK (0.007 m); `test_sim_mapping` OK (recall 1.000); `test_sim_navigation` OK (0.00 m).
  - **`test_sim_survey_lidar` düştü** (`partial`): LiDAR 40 s kesikken GLIM odometrisi yalnız IMU ile 5 → 145 m kaydı. Odometri yeniden konumlanmıyor; köprü hepsini reddetti, 60 s "localization not current".
- Varsayılan kaynak yine `global` (`IKA_GLIM_POSE_SOURCE=odom` deney seçeneği). Global + sıkı hız sınırı da LiDAR kaybında düştü: GLIM'in LiDAR dönüşündeki yeniden konumlanma sıçramasını hız sınırı reddediyor. g11 (global + sınır): a 0.19 m, b `ABORTED`.
- Sonuç: hız sınırı ve odometri kaynağı dağda yardım ediyor ama LiDAR kesintisinden kurtulmayı bozuyor. `develop`'a gönderilmedi.
- Sonraki adım: GLIM sustuktan (kesinti) sonra gelen ilk düzeltmeleri "yeniden kilitlenme" olarak ayrı değerlendirmek (hız sınırı yok, yalnız ardışık adayların tutarlılığı); ya da normalde odometri, sapınca global poz. Ardından dağ ×3 + LiDAR kaybı ×3 + tarama.
- Yeniden kilitlenme kuralı (köprü, `relock_gap_s` 2.0): GLIM 2 s'den uzun sustuysa, sonraki düzeltmelere hız ve yol sınırı uygulanmaz; 20 ardışık aday öteleme ve yönde tutarlı olmalı.
  - LiDAR kaybı: köprü bu kez kabul etti (2 kez), ama kabul edilen poz 2.05 m yanlış (sınır 0.2 m). **Seyreltme açıkken GLIM'in LiDAR dönüşündeki yeniden konumlanması yanlış**; kırpma modunda 0.001 m'ydi. Aynı kök neden adayı: alt haritalardaki düz zemin eşleşmeyi yanıltıyor.
  - Dağ g12: a 0.16 m (en iyi), b 0.69 m.
- Gün sonu durumu (2026-11-29 13:05):
  - zirve 12/12 (ekranlı koşular), dönüş 3/12 geçti;
  - LiDAR kesintisinden kurtulma seyreltmeyle bozuluyor;
  - `develop` etkilenmedi (orada kırpma varsayılan).
- Sonraki adım (planlı):
  1. GLIM'e kayıt (odometri) için seyreltilmiş, global harita ve yeniden konumlanma için zeminsiz bulut verme yolu (iki ayrı girdi mümkün mü, GLIM yapılandırması incelenecek).
  2. Olmazsa seyreltmeyi yalnız tümsek arazide açmak (aracın altındaki zemin düzlemin altına düşüyorsa).
  3. Sonra dağ ×3 + LiDAR kaybı ×3 + tarama + tam kabul.

Akşam (2026-11-29 17:00–), "düşen zemin" modu ve konteyner farkı:

- GLIM tek nokta bulutu girişi alıyor; global harita odometri karelerinden kurulan alt haritaları kullanıyor. Kayda ve global haritaya ayrı bulut vermek mümkün değil (planın 1. seçeneği düştü).
- Yeni mod `glim_ground:=fall` (`IKA_GLIM_GROUND=fall`, `terrain_hazards.falling_ground`): gövde düzlemi kırpması, ama arazinin gövde zemin düzleminin 0.3 m'den fazla altına düştüğü sütunlarda zemin 0.25 m'de bir nokta olarak tutuluyor (doruk kenarı, iniş). Düz ve yükselen arazide kırpma ile aynı. Birim testi eklendi.
- `ika-gui-test`'te LiDAR kesintisi (`test_sim_survey_lidar`) üç yapılandırmada da düştü:
  - `fall` + yeniden kilitlenme: GLIM dönüşte 8.8–9.7 m yanlış; yeniden kilitlenme bunu kabul etti, son hata 5.18 m;
  - `crop` + WIP köprüsü: aynı, 8.9 m;
  - **`develop` kodu**: GLIM 4.0 m yanlış kaldı; köprü reddetti (konum doğru, 0.003 m), ama 60 s "localization not current" ile tarama `partial`.
- Aynı test `ika-r8`'de (`develop` koduyla daha önce 6/6 geçmişti) GLIM'in dönüş sapması 1.2 m ve birkaç saniyede düzeliyor. **Ekranlı konteyner (gerçek GPU, farklı zamanlama) GLIM'in yalnız IMU ile kaymasını büyütüyor**; öğleden sonraki "seyreltme yeniden konumlanmayı bozuyor" sonucu (2.05 m) bu yüzden kesin değil. LiDAR kesintisi ölçümleri yalnız `ika-r8`'de sayılır.
- `ika-r8`, `fall`:
  - l1 (yükseklik takibi açık, τ 2 s): konum 0.001 m, ama tarama `partial` (erişilebilir yalnız 3.1 m², 4.1 m² sahte engel). Aday: kesinti sonrası GLIM yükseklik sıçramasının takip edilmesi (önceki gözlemle aynı).
  - l2 (`IKA_GLIM_LEVEL_Z_TAU=0`): **geçti**; tarama `completed`, 12/12 m², son hata 0.02 m.
  - m1 (`fall`, τ 0, dağ): a `ABORTED` zirveye 7.1 m kala; harita yüksekliği gerçeğin 0.45 m üstünde. Yükseklik takibi dağda gerekli.
- Köprüde yükseklik takibi düzeltmesi:
  - takip, sağlık kapısından önce çalışıyordu; köprü düzeltmeyi reddetse de yükseklik GLIM'e kayıyordu; artık yalnız kabul edilen düzeltmeyle güncelleniyor;
  - takip GLIM yüksekliğinin değişimini izliyor; ardışık iki GLIM pozu arasında `level_z_max_step_m` (0.1 m) üstü sıçrama ve GLIM sessizliği boyunca olan değişim bir ofsete yutuluyor;
  - yeniden kilitlenmeye de yol orantılılık (`plausible`) şartı eklendi.
  - r3 (`fall`, τ 2 s, yeni köprü): LiDAR kaybı **geçti** (0.006 m, 12/12 m²).
  - m2 (`fall`, dağ): a `ABORTED`, yine 7.1 m kala. Konum iyi (≤ 0.15 m), kontrolcü 195 kez "collision ahead". `fall` zirve yaklaşımında başarısız; bu konteynerde `thin` ile zirve önceki koşularda başarılıydı.
- `thin` + yeni köprü (`ika-r8`):
  - r1: LiDAR kaybı **geçti** (0.001 m, 12/12 m²). Öğleden sonraki "seyreltme yeniden konumlanmayı bozuyor" sonucu ekranlı konteynerin etkisiydi.
  - m1: a 0.18 m; b 1.02 m (eşik 0.6). İnişte global poz odometriden ayrıldı (0.27 → 1.01 m), odometri çoğunlukla 0.02–0.1 m.
- Karma poz kaynağı (`glim_pose_source: hybrid`, `IKA_GLIM_POSE_SOURCE=hybrid`, köprüde `OdomAnchor`):
  - poz = sabit hizalama × GLIM odometrisi;
  - hizalama yalnız oturmuş global pozdan alınıyor (20 ardışık hizalama 0.05 m içinde): başlangıçta, GLIM 2 s'den uzun sustuktan sonra ve hizalanmış odometri global pozdan 20 güncelleme boyunca 2 m'den uzak kalınca (kaçış);
  - oturana kadar global poz kullanılıyor. Birim testleri eklendi.
  - hyb_m1 (`thin` + `hybrid`): LiDAR kaybı **geçti** (sessizlikte global poza geçti, oturunca yeniden odometriye bağlandı); dağ a 0.23 m, b 1.96 m.
- GLIM odometri ayarı (`max_iterations` 8 → 16, `target_downsampling_rate` 0.1 → 0.25): dağ b 0.43 / 0.36 / 1.06 m (2/3). 20 / 0.5 ile 0/3 (5.87 / 0.89 / 0.67 m). Fark koşular arası oynamadan küçük; ayar geri alındı.
- Tanıya damga eşleşmeli GLIM hatası (en son mesaj, GLIM'in sürüşteki gecikmesini de hata sayıyordu) ve IMU tepeleri eklendi:
  - dönüşte GLIM odometrisi iniş boyunca iyi (0.06–0.2 m), global poz 0.6 m'ye kayıyor; başlangıca son ~14 m'de, düz zeminde IMU sakinken (0.1–2 m/s²) odometri 0.2 → 1.5 m kayıyor; bir koşuda 12–13 m kaçtı;
  - IMU tepeleri dağ ağı üzerinde 7–54 m/s² (0.5 m ızgaralı ağ temasında sarsıntı); kaçışın IMU sıçramasından olmadığı görüldü.
- Kayıt + tekrar oynatma düzeneği (`ros2 bag` ile LiDAR, IMU, gerçek konum; GLIM ve seyreltme düğümü kayıt üzerinde `use_sim_time:=false` ile; damga eşleşmeli hata). İlk 100 s'de çevrimiçi eğriyi tekrarlıyor (0.07 / 0.24 / 0.43 / 0.50 m, çevrimiçi 0.07 / 0.26 / 0.45 / 0.50 m). Kayıt yükü koşuyu biraz bozuyor (iki kayıt koşusunda da araç zirvede takıldı).
  - Aynı kayıtta `thin`, `crop`, `fall` ve 16 yineleme: çıkışta hepsi aynı (40 s 0.25–0.29 m, 60 s 0.40–0.47 m). Hata başlangıçtan uzaklıkla orantılı.
  - **Kök neden: GLIM'in ilk pozu, araç yerinde dururken (gerçek yön 0.00°), ±1.6–1.8° rastgele yönle başlıyor** (iki kayıtta −1.62° ve +1.75°, sonra sabit). Köprü map'i GLIM dünyasına eşitlediği için bütün harita bu kadar dönük; 20 m ötedeki zirve hedefi gerçekte ~0.6 m yanlış yerde. Zirvede ölçülen 0.3–0.6 m "hata"nın büyük kısmı kayma değil bu dönüklük. Kırpma modunda (`develop`) de aynı başlatma var.
- Köprüye `anchor_map_to_start` (varsayılan açık, `start_anchor`): ilk GLIM pozunda yön ve konum farkı bir kez ölçülüyor ve bundan sonra bütün GLIM pozlarına uygulanıyor. Map aracın başlangıç pozu ve yönünde başlıyor; yerçekimi hizası (roll/pitch) değişmiyor. Konu, çerçeve, şema değişmedi; yalnız `map`'in yönü artık başlangıç yönü. Birim testi eklendi.
- `anchor_map_to_start` ile (`thin` + global, `ika-r8`): ilk GLIM yön sapması −1.48°, −1.25°, +0.18° sıfırlandı. Zirve 3/3 (0.14 / 0.30 / 0.36 m), dönüş 1/3 (1.88 / 0.53 / 0.83 m).
  - İnişte global poz 0.35–0.67 m kayarken odometri 0.02–0.08 m. Başlangıca son metrelerde (harita x ≈ 2'yi batıya geçince) GLIM 1.5–14 m kaçtı. Bu yer bütün başarısız dönüşlerde aynı.
  - Başlangıcın çevresinde batıda hiç nesne yok: başlangıç (dünya x −52) serpme alanının kenarına (x −60) 8 m uzakta; apron ağaçları doğu ve kuzeyde. Araç dönüşte batıya bakarken öndeki LiDAR yalnız düz zemin görüyor.
- Dünya `rough_terrain_v0.5`: serpme alanına ayrı tohumlu bir batı şeridi (`scatter.margins`, x −90…−60, aynı yoğunluk: 27 ağaç, 15 kaya). Var olan nesnelerin yeri değişmedi (eski ve yeni SDF farkı yalnız şerit modelleri); dünya birim testleri geçti.
- **w5h m1–m3 (`thin` + `hybrid` + `anchor_map_to_start` + v0.5): 3/3 geçti.** Zirve 0.28 / 0.31 / 0.24 m; dönüş 0.23 / 0.17 / 0.15 m; yol boyunca en büyük konum hatası 0.13 / 0.26 / 0.41 m.
- Aday `4586fa2` (`feature/r16-slopes-wip`): `hybrid` seyreltme modunda varsayılan. Sayılı doğrulama (`sim-v0.3` kontrol listesi) başladı.
