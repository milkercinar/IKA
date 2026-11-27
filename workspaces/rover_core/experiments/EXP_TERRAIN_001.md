# EXP_TERRAIN_001 — Fizik denemesi: L1 paletli araç gerçek eğim, basamak, merdiven, yan eğim ve tepe üstünde (DART)

## Deney Başlığı

MVP R16 dilim 0 (ADR "R16 Zorlu Arazi Kapsamı"). Önceki dünyanın fizik zemini düzdü. Bu deneme, Fortress `TrackedVehicle` + DART 6.13 temas yüzeyi ile L1 paletli aracın gerçek eğimli geometride nasıl davrandığını ölçer. Zorlu arazi dünyası, araç sınırlarının simülasyon yer tutucuları ve dağlık arazi için çarpışma biçimi (yükseklik haritası ya da 3B yüzey) bu sonuca göre seçilir.

**Durum: keşif, eşiksiz** (EXP_SLAM_003 gibi). Kabul deneyi değildir. Sonuçlar yer tutucu seçimi içindir; gerçek araç yeteneği değildir.

## Hipotez

Ölçülecekler koşudan önce yazıldı (2026-11-24):

1. Rampalar 10°–35° (1.0 m yüksekliğe, 3 m platform, aynı açıyla iniş): tırmanabildi mi, iniş tamam mı, yarı yolda 5 s durunca geri kayma, takılma noktası, en büyük pitch.
2. Basamaklar 0.08–0.25 m: aşıldı mı, takıldı mı.
3. Merdivenler (0.15/0.35 m 23°, 0.17/0.30 m 29.5°, 0.20/0.25 m 38.7°): sahanlığa çıktı mı, indi mi, en büyük pitch/roll.
4. Yan eğim 10°/20°/30°: düz giderken yana kayma, durunca kayma, yerinde 90° dönüşte kayma ve düşme.
5. Tepe (en dik ~17°): 3B yüzey (OBJ) ve yükseklik haritası çarpışması; içinden düşme (z < 0), takılma, geçiş.
6. Gerçek zaman oranı (RTF).

Beklenti (yalnız tahmin): palet makarası yarıçapı 0.12 m, bu yüzden basamak sınırı bu civarda. Merdivenler L1 stadyum paletle zor. 30°'nin üstünde kayma. Yükseklik haritası DART'ta desteklenmeyebilir.

## Ortam

Gazebo

- Experiment ID: EXP_TERRAIN_001
- Tarih/saat: 2026-11-24
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `origin/develop` `05ae715` kurulumu; deneme dünyası ve testi kaydedilmemiş ölçüm varyantıdır (sonuç sonrası depoya alınacak parçalar ayrı commit'te)
- Container image / config: `ika-r8` (`ika-dev-sim`); araç `sandbox_dimensions.yaml` (palet 1.3 × 0.15 × 0.24 m stadyum, toplam ~40 kg yer tutucu), `vehicle_model.yaml` (sürtünme yer tutucu)
- World/environment: deneme dünyası (`ika_survey_field` adıyla), şeritler x = 20'den başlar; zemin ve geometri sürtünmesi mu = 1.0. Araç `/sim/vehicle/cmd_vel` ile doğrudan sürülür (otonomi ve `rover_vehicle` kapıları yok); ölçüm Gazebo gerçek konumundan.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1 (palet-zemin etkileşimi doğrulanmamış)

## Sonuç

Deneme 0 (2026-11-24 18:38, sayılmadı): Gazebo dünyayı yüklerken çöktü (segmentation fault). Tepenin OBJ çarpışma yüzeyinde köşe normalleri yoktu. DART uyardı ("submesh ... does not have a normal count [0] that matches its vertex count [38400]. This submesh will be ignored!") ve ardından ODE çarpışma katmanı `OdeMesh::fillArrays`'te çöktü.

**Kural (zorlu arazi dünyası için):** DART + ODE çarpışma yüzeyleri (mesh) köşe normalleri içermelidir. Mevcut `terrain_v0.2` kabartısı yalnız görsel olduğu için etkilenmiyordu.

Normaller eklendi. Deneme ikiye bölündü: A (rampa, basamak, merdiven, yan eğim) ve B (3B yüzey ve yükseklik haritası tepeleri). Böylece B çökerse A'nın verisi kaybolmaz.

### Deneme A (2026-11-24 18:56, 18 şerit, 0.5 m/s, 1 332 s duvar)

| Şerit | Sonuç | En büyük pitch / roll |
|---|---|---|
| Düz | 20 s'de 9.87 m (komut 0.5 m/s → %99) | 0 / 0 |
| Rampa 10°, 15°, 20°, 25°, 30° | tırmandı, platformu geçti, indi | 10.0 / 15.2 / 20.7 / 25.6 / 30.7° |
| Rampa 35° | **tırmanamadı**: z 0.69'da (1.0 m'nin yarısı) kaldı, 20.40 m'ye geri kaydı | 35.0° |
| Basamak 8 cm | çıktı | 9.9° |
| Basamak 12, 16, 20, 25 cm | **çıkamadı**: ön makara basamağa dayandı (x 19.35 = basamak kenarı − 0.65 m) | — |
| Merdiven 15/35, 17/30, 20/25 (23°/29.5°/38.7°) | **çıkamadı**: ilk basamakta | — |
| Yan eğim 10°, 20°, 30° | 9.5 m düz gitti, yana kayma 0.00 m; yerinde dönüş kayma ≤ 0.03 m, devrilme yok | roll 10/20/30° |

- Yarı yolda durma: komut kesildikten sonra 5 s'de rampa yönünde 0.11–0.15 m. Açıdan bağımsız, düzde de benzer. Bu, ivme sınırıyla duruş mesafesi, geri kayma değil. Ölçüm C'den itibaren işaretli (eksi = geri).
- Yan eğimde sürtünme (mu 1.0) 30°'yi tutuyor (tan 30° = 0.58 < 1). Gerçek gevşek zeminde kayma olur; simülasyon bunu göstermez.
- Basamak sınırı: stadyum paletin ön makarası 0.12 m yarıçaplı, ekseni yerden 0.12 m yukarıda. Eksen yüksekliğine eşit ya da üstündeki bir basamağa tekerlek gibi çıkamaz. Merdiven de bu yüzden çıkılamıyor.

### Deneme B (2026-11-24 19:18): tepeler

| Şerit | Sonuç |
|---|---|
| Tepe, 3B yüzey (OBJ, normalli, 16 × 16 m, 1.5 m, en dik ~17°) | geçti, en büyük pitch 16.8°, içinden düşme yok (en düşük z 0.12) |
| Tepe, yükseklik haritası (129 × 129 PNG, aynı tepe) | geçti, pitch 17.1°, içinden düşme yok |

İkisi de DART'ta çalışıyor. Zorlu arazi dünyası için **3B yüzey** seçildi: çukur ve delik yapılabiliyor, üretici zaten OBJ yazıyor.

### Ara sonuç

- Simülasyon yer tutucusu (L1): yokuş ≤ 30° tırmanılır, 35° tırmanılamaz; basamak ≤ 8 cm. Yan eğim sürtünme yüzünden sınırlanmıyor.
- Sahip gereksinimi "tank merdiven çıkabilecek" ile L1 stadyum palet uyuşmuyor. Deneme C: aynı 1.3 m boy içinde önü kalkık palet (35° ön eğim, ön makara ekseni 0.27 m yukarıda) ve ön gövde alt kısmı yerden 0.33 m. Yalnız denemedir; gerçek palet profili Ahmet'in tasarımından gelir.

### Deneme C (2026-11-24 19:26 ve 19:42): önü kalkık palet (yalnız deneme URDF'si)

Aynı 1.3 m boy. Zemin teması arka makaradan x = 0.15'e kadar, sonra 35° yükselen kayış ve ön makara (ekseni 0.27 m yukarıda). Ön gövdenin alt kısmı yerden 0.33 m'de. Kanonik model değişmedi.

| Şerit | A (stadyum) | C (önü kalkık) |
|---|---|---|
| Basamak 12 / 16 / 20 cm | çıkamadı | çıktı ve geçti (pitch 33–36°) |
| Basamak 25 cm | çıkamadı | üstüne çıktı, takıldı |
| Merdiven 15/35 (23°) | çıkamadı | ilk basamakta ~60 s takıldı, sonra çıktı ve indi |
| Merdiven 17/30 (29.5°) | çıkamadı | çıktı ve indi |
| Merdiven 20/25 (38.7°) | çıkamadı | çıkamadı |
| Rampa 20° / 30° | geçti, pitch 20.7° / 30.7° | geçti, ama pitch 57.0° / 71.1° |
| Yerinde 90° dönüş komutu (yan eğim 30°) | 124° | 174°, 0.16 m kayma |

- Büyük yatma açıları hep **platformdan inişe geçilen kenarda** (rampa 20°: x 26.36, kenar 25.75; rampa 30°: x 25.45, kenar 24.73; merdiven sahanlık sonu). 45°'nin üstünde 1.2–4.0 s.
- Neden: zemine değen palet boyu kısaldı (≈ 0.68 m, stadyumda 1.06 m). Tepe aşılırken burnu taşıyan bir temas kalmıyor; kütle merkezi kenarı geçince araç öne devriliyor.

### Sonuç ve karar

1. Fizik: DART + `TrackedVehicle` gerçek eğim, basamak, merdiven ve 3B yüzey/yükseklik haritası tepelerinde çalışıyor. 3B yüzey çarpışmasında köşe normalleri zorunlu.
2. Kanonik L1 araç (stadyum palet) için simülasyon yer tutucuları:
   - tırmanılan yokuş ≤ 30° (35° değil);
   - basamak ≤ 8 cm;
   - merdiven yok;
   - yan eğim 30°'ye kadar kaymadan (sürtünme 1.0; gerçek gevşek zemin değil).
3. Merdiven çıkmayı yalnız palet geometrisi değiştiriyor. Basit bir önü kalkık profil merdiveni açıyor ama kenar geçişinde öne devrilme getiriyor. Bu yüzden deneme profili kanonik modele alınmadı. Otonomi merdiveni geçilmez saymaya devam eder (güvenli taraf). Merdiven kipi gerçek palet tasarımı gelince açılır.
4. Mekanik ekibe çıkan gereksinimler (`_shared/HANDOFF.md`): öndeki yaklaşma açısı ya da flipper; en az iki basamak burnunu kapsayan zemin temas boyu (17/30 merdivende ≥ 0.69 m); kenar geçişinde öne devrilmeyi önleyecek kütle merkezi konumu.
5. Gerçek zaman oranı: A denemesi 18 şerit 1 332 s duvar; ölçüm ayrı yapılmadı.

- Simülasyondur. Gerçek aracın eğim/basamak/merdiven yeteneğinin kanıtı değildir.
