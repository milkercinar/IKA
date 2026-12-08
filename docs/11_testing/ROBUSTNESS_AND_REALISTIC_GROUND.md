# R18 — Sağlamlık Kampanyası ve Gerçekçi Zemin (simülasyon)

Durum: PLAN (2026-11-30, Oğuzhan Elmas kararı). **Öncelik R17'den (renkli LiDAR) önce.**

Kapsam: `SIMULATION_ONLY`.

- Bu belgedeki zemin değerleri (çakıl boyu, ot boyu, pürüz, sürtünme) simülasyon yer tutucusudur. Gerçek bir alanın ölçümü değildir.
- Fiziksel doğrulama H hattındadır.
- Taranmış zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz. Ot ve çakıl belirti gizleyebilir; bu da yalnız "belirti yok", asla "temiz" değildir ([MINE_AWARE_AREA_SURVEY.md](../00_overview/MINE_AWARE_AREA_SURVEY.md)).

## Neden

Oğuzhan, 2026-11-30: "bence hata payı çok. ayriyetten şunu öngörmemiz lazım. gerçek testlerde yer de dümdüz olmayabilir. çakıllı, otlu, ya da başka şekilde."

`sim-v0.3` kontrol listesi geçti (EXP_RELEASE_004), ama sağlamlık kanıtı zayıf:

1. **3 koşu istatistik değildir.** Aynı yapılandırmada sonuçlar çok oynuyor:
   - dağ dönüşü geliştirme koşularında 0.15–1.96 m arasında değişti;
   - GLIM ayar denemelerinde 2/3 ile 0/3 arasındaki fark koşudan koşuya oynamadan ayrılamadı (EXP_TERRAIN_004).
2. **Bulunan kök nedenler başka yerlerde de olabilir:**
   - GLIM'in ilk pozu rastgele ±1.6–1.8° yönle başlıyordu;
   - nesnesiz düzlükte GLIM 1.5–14 m kaçtı;
   - ekranlı konteyner GLIM'in davranışını değiştirdi.
3. **Simülasyon zemini idealdir:** düzlem pürüzsüz, dağ düzgün bir ağ, nesneler belirgin silindir ve kutular. Gerçek arazide çakıl, ot, toprak tümsekleri, tekerlek izleri, çamur ve bunların karışımı olur. Bunlar üç zinciri birden etkiler:
   - **konum:** LiDAR zemin dokusu, sarsıntılı IMU, palet kayması;
   - **harita:** ot engel ya da yüksek zemin sanılabilir, çakıl sahte basamak üretebilir;
   - **sürüş:** kayma, takılma, titreşim.

## Hedefler

1. **Ölçüm:** her parkur için geçme oranı ve hata dağılımı. Tek tek geçti/kaldı yetmez.
2. **Zemin çeşitliliği:** çakıl, ot, pürüz, kaygan ve karışık zeminde aynı ölçümler.
3. **Dayanıklılık:**
   - GLIM tutunacak şey görmediğinde araç kendi tahminiyle sınırlı gider ya da durur, kaçmaz;
   - harita geçilebilir örtüyü engelden ayırır, ayıramıyorsa "belirsiz" der.
4. **Genelleme:** tek bir dünyaya ayar yapılmaz. Dünya tohumları değiştirilerek denenir.

## Ölçüm kuralları (bütün R18 deneyleri)

- Eşikler ve koşu sayısı koşudan önce deney kaydına yazılır, sonra değiştirilmez.
- Her parkurda en az 10 koşu. Rapor:
  - geçme oranı;
  - ortalama, p95 ve en kötü konum hatası (gerçek konuma göre, damga eşleşmeli);
  - süre;
  - düşme ve tehlike girişi.
- Bir seferde tek değişken değişir (A/B). Fark koşular arası oynamadan küçükse "etkisiz" yazılır.
- GLIM ayarı, kayıt + tekrar oynatma düzeneğiyle aynı veride karşılaştırılır (EXP_TERRAIN_004: `ros2 bag` kaydı, `use_sim_time:=false` ile GLIM, damga eşleşmeli hata).
- Ölçüm yalnız `ika-r8` (ekransız) konteynerinde yapılır. `ika-gui-test` yalnız izlemek içindir; GLIM'in yalnız IMU ile kaymasını büyütüyor.
- Her koşu öncesi konteyner yeniden başlatılır: CycloneDDS "failed to create domain" açılış hatası arta kalan süreçlerden geliyor.

## Zemin çeşitleri (simülasyon parkurları, yer tutucu değerler)

| Kod | Zemin | Sim yaklaşımı | Neyi zorlar |
|---|---|---|---|
| Z1 | Mikro pürüz, tümsekli toprak | Zemin ağına tohumlu ±2–10 cm pürüz (birkaç dalga boyu) | Zemin düzlemi tahmini, eğim gürültüsü, IMU sarsıntısı, sahte basamak |
| Z2 | Çakıl | Çok sayıda küçük çarpışmalı taş (1–6 cm), yoğunluk bölgeleri | Palet sarsıntısı ve kayma; LiDAR zemin dokusu; engel bandının (0.15 m) altında kalan pürüz |
| Z3 | Ot ve örtü | LiDAR'a görünen, çarpışmasız ince nesneler (10–40 cm; seyrek, sık) | Harita otu engel ya da zemini yüksek görebilir; GLIM zemin seyreltmesi otu zemin sanabilir; ot belirti gizler |
| Z4 | Kaygan ya da yumuşak zemin | Düşük sürtünmeli bölgeler (çamur, ıslak çim) | Palet kayması → EKF hatası; köprünün kayma payı (hız sınırı) |
| Z5 | Karışık | Eğim + çakıl + ot + tümsek bir arada | Hepsi birden; dağ ve eğim parkurlarının gerçekçi sürümü |
| Z6 | Özniteliksiz düzlük | Geniş, nesnesiz düz alan | GLIM dejenerasyonu; bekçi testi |

- Gazebo otun içinden geçen ışını, esneyen bitkiyi ve gerçek çakıl fiziğini taklit edemez. Yaklaşım ve sınırı her deneyde yazılır.
- Mevcut `rough_terrain` parkurları (P1–P9) kaldırılmaz; Z parkurları ek olarak gelir.

## Yazılım işleri

1. **GLIM dejenerasyon bekçisi.**
   - Taramadaki dikey yüzey bilgisinden yatay gözlenebilirlik ölçülür (ör. yüzey normallerinin yatay bileşen dağılımı ya da kayıt Hessian'ının en küçük özdeğeri).
   - Zayıfsa köprü GLIM düzeltmesini almaz, araç EKF ile sınırlı mesafe gider ya da durur.
   - Güçlenince güvenli yeniden kilitlenme yapılır.
   - Mevcut köprü kuralları (hız sınırı, yol orantılılığı, karma poz kaynağı) korunur.
   - Konu gerekirse iç ad alanında (`/glim_ros/*` ya da düğüm içi); sözleşme konusu gerekiyorsa ADR.
2. **Örtü ve zemin ayrımı (harita).**
   - Ot: geçilebilir ama belirsiz örtü. Çakıl ve pürüz: engel değil.
   - Kaya ve kütük: engel. Ayrım yapılamıyorsa "belirsiz", asla "güvenli".
   - Zemin modeli: zemin bandı, eğim tahmini ve temas yüksekliği düzeltmesi gürültülü zeminde.
3. **Sürüş:** kayan ve titreşimli zeminde devrilme bekçisi, ileri harita kapısı ve hız davranışı.
4. **Sensör gerçekçiliği:**
   - LiDAR gürültüsü ve nokta düşmesi;
   - IMU sapması;
   - palet kayması.

   Değerler aday donanım verisi gelene kadar yer tutucu (uydurma kalibrasyon yok).

   - Bugünkü simülasyon sensörleri iyimser (2026-11-30):
     - IMU'da sapma yok, jiroskop gürültüsü çok düşük (0.0002);
     - LiDAR'da hareket bozulması (taramanın dönerken kayması) yok.

     Simülasyonda geçen bir parkur, gerçek sensörde daha kötü sonuç verebilir.
   - İleride ayrı bir "MEMS yer tutucu" sensör profili (sapma ve gürültü açık) ile aynı parkurlar yeniden ölçülebilir; değerler aday IMU veri sayfası gelince sabitlenir.
   - Açık arazide asıl çözüm GNSS'tir (UM982 aday; envanter kanıtı değil). Dejenerasyon bekçisi simülasyonda yalnız zararı sınırlar; GNSS füzyonu ayrı bir iştir ve sözleşme değişikliği gerekiyorsa ADR ister.
5. **Regresyon:** bulunan kök nedenler için test.
   - `map` başlangıç yönünde (GLIM ilk yönü);
   - LiDAR kesintisinden kurtulma;
   - nesnesiz düzlükte kaçış yok.

## Dilimler (sıra)

- **R18.1 — Çoklu koşu ölçüm altyapısı ve temel çizgi.**
  - Çok koşulu çalıştırıcı ve özet tablosu (geçme oranı, ortalama, p95, en kötü).
  - Mevcut parkurlar (dağ, eğim, çukur/hendek, LiDAR kaybı, eşleme, tarama) `sim-v0.3`'te ≥10 koşu: bugünkü gerçek hata payı.
- **R18.2 — Dejenerasyon bekçisi + Z6 parkuru.**
- **R18.3 — Z1 pürüz + Z2 çakıl dünyası.** Konum ve harita ölçümü; zemin modeli düzeltmeleri.
- **R18.4 — Z3 ot ve örtü.** Harita ayrımı; GLIM seyreltmesinin örtüyle davranışı.
- **R18.5 — Z4 kaygan zemin.** Kayma, EKF ve köprü payları.
- **R18.6 — Z5 karışık parkur ve dünya tohumu taraması.** Genelleme.
- **R18.7 — Sürüm kararı.** `sim-v0.4` kapsamı Oğuzhan'ındır.

## Kabul kriterleri (öneri; eşikler her deneyde koşudan önce sabitlenir)

- [ ] Mevcut parkurların her biri ≥10 koşuda ≥9 geçiyor; ortalama, p95 ve en kötü hata kayıtlı.
- [ ] Z6'da kaçış yok: konum hatası eşik altında, ya da araç durup gerekçeli sonuç veriyor.
- [ ] Z1–Z5'in her birinde çıkış-dönüş ve tarama ≥10 koşuda ≥9 geçiyor.
  - Çakılda sahte engel yok.
  - Otta tarama "belirsiz" ya da gerekçeli sonuçla bitiyor; "safe/clear" yok.
- [ ] En az iki farklı dünya tohumunda aynı sonuç.
- [ ] Düz alan ve `sim-v0.3` regresyonu geçiyor.

## Bağlantılar

- [SIM_V0_3_RELEASE_CHECKLIST.md](SIM_V0_3_RELEASE_CHECKLIST.md): açık sınırlar.
- EXP_TERRAIN_004 ve EXP_RELEASE_004 (`workspaces/rover_core/experiments/`): kök nedenler, kayıt + tekrar oynatma.
- [ROUGH_TERRAIN_AUTONOMY.md](../05_autonomy/ROUGH_TERRAIN_AUTONOMY.md).
- [ROUGH_TERRAIN_TEST_WORLD.md](../08_simulation_gazebo/ROUGH_TERRAIN_TEST_WORLD.md).
- [TEST_AND_EXPERIMENT_STANDARD.md](TEST_AND_EXPERIMENT_STANDARD.md).
