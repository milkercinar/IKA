# EXP_NAV_032: Dağ parkurundaki "bilinen takılma noktası" (yalnız kayıt incelemesi)

## Deney Başlığı

`test_sim_terrain_mountain`'da `a_summit` ayağı geçmiş koşularda tekrar tekrar aynı yerde `status 6` ile düşüyor (EXP_NAV_028: 156 koşuda 13).
- Bu kayıt yeni koşu içermiyor. Var olan günlükler incelendi.
- Kod ya da parametre değişmedi.

**Kim:** İnsan sahibi Oğuzhan Elmas. İşi yapan Oğuzhan Elmas, 2026-12-09, gündüz otonomi çalışması sırasında. Mod `SIMULATION_ONLY`.

## Yöntem

- `~/ika_r18_runs` altındaki bütün dağ günlüklerinde `a_summit: status 6` arandı. 16 düşüş bulundu.
- Her düşüşte harita kapısının "mapped hazard ahead at (x, y)" satırları sayıldı.
- Geçen koşuların yolu, 8 saniyede bir yazılan gerçek konumdan okundu.
- Dağ geometrisi ve çevresindeki öğeler `generate_rough_terrain.py` + `rough_terrain.yaml` ile hesaplandı (deterministik, tohum 20261127).

## Bulgular

**1. 13 düşüş aynı yerde.**
- Araç (map) ≈ (14.2–14.4, 2.9–3.2), z ≈ 1.7, yuvarlanma (roll) ≈ −20° iken duruyor. Zirve hedefine 5.5–5.9 m kalıyor.
- Harita kapısı her seferinde "forward zeroed (mapped hazard ahead at (15.6, 3.4))" (ya da (15.4–15.6, 3.4–3.8)) diyor.
- RPP her döngüde "collision ahead" diyor; "Controller patience exceeded" oluyor.
- Kurtarmalar (`spin`, `wait`, `backup`) başarılı ama yeniden plan aynı yerden geçiyor. 6 denemede ~90–110 s içinde `ABORTED`.
- Dönüş ayağı `b_back` her seferinde başarılı.

**2. Diğer üç düşüş ayrı yerde:** `count_mountain` 1 ve 3 ile tanı amaçlı `acc1`. Bunlar eski adaylara ait.

**3. Dar boşluk.** Takıldığı yer, zirvenin batı yamacında (eğim ~21°) bir ağaç ile bir kaya arasındaki boşluk:
- ağaç (15.5, 2.0), gövde yarıçapı 0.20 m;
- kaya (16.0, 4.0), yarıçapı 0.44 m;
- yüzeyler arası ≈ 1.42 m. Haritada kaya dibindeki ölümcül hücre (15.6, 3.4) ile ağaç arası ≈ 1.2 m.
- Dolgulu ayak izi 0.97 m genişliğinde, 1.7 m uzunluğunda. Bu boşlukta her yanda ≈ 0.1 m kalıyor ve araç −20° yuvarlanmayla yan yatık.

**4. Planlayıcı noktasal.**
- NavFn yolu yalnız merkez hücreye bakarak çiziyor: içte kalan 0.49 m yarıçapı geçen boşluk "geçilebilir" sayılıyor.
- RPP ve harita kapısı ise tam dikdörtgen izi denetliyor ve geçişi reddediyor. İki katman anlaşamıyor; yeniden plan hep aynı boşluğu seçiyor.

**5. Geçen koşular güneyden gidiyor.**
- Geçen koşular x ≈ 9–12'de güneye sapıyor: (11.6, −0.5) → (13.6, −1.5) → (16, −0.6) → zirve.
- Bu yol ağaç (13.5, 0.0) ile zirve ağacı (15.5, −2.5) arasından geçiyor; boşluk ≈ 4 m.
- Düşen koşular aynı yerde kuzeye sapıyor: (9.5, 1.4) → (11.8, 1.8) → (14.2, 2.9).
- Hangi yolun seçildiği, o anda hangi öğelerin haritada görüldüğüne bağlı.

**Mayın kuralı:** bu boşluk yalnız bir hareket sorunu. "Geçilebilir" kelimesi burada güvenli ya da temiz anlamına gelmez.

## Çözüm seçenekleri (sahibin kararı; bugün uygulanmadı)

**a) Ayak izini bilen planlayıcı (Nav2 Smac Hybrid-A* ya da State Lattice).**
- Yol aracın dikdörtgen iziyle denetlenir; sığmayan boşluk planlanmaz.
- En doğru çözüm, ama büyük değişiklik: planlayıcı değişir, bütün parkurlar yeniden ayarlanır ve tam regresyon gerekir.
- Dar geçit (1.5 m) ve iki engel arası geçiş hedefleri de bu planlayıcıyla yeniden ölçülmeli.

**b) Yalnız global maliyet haritasında daha geniş dolgu (ör. 0.25 m).**
- Ucuz, ama 1.5 m dar geçidi ve "iki engel arasından geçiş" hedefini de kapatır. Sahibin 2026-12-05 isteğiyle çelişir. Önerilmez.

**c) Takılınca o boşluğu bir süre pahalı kılan kurtarma.**
- Nav2 davranış ağacına ya da gateway'e geçici maliyet eklenir (EXP_NAV_017 fikri).
- Yeni bir maske gerekirse kontrat değişikliği, yani ADR gerekir.

**Öneri:** (a), ayrı bir deney dalında, ayrı gün.

## Ek bulgu: rampa tepesi kilidi (EXP_NAV_031 keşif koşusu, 2026-12-09 11:00–11:11)

Yalnız kayıt incelemesi; kod değişmedi. Kaynak: `~/ika_r18_runs/nav031/explore`.

**Olay:** B5'te araç rampanın tepesinde, harita (−6.97, −0.24), z 0.92'de kilitlendi. Sonraki B6, B7 ve eve dönüş aynı yerde düştü.
- RPP her döngüde "collision ahead" dedi.
- `spin` ve `backup` anında "Collision Ahead - Exiting" ile düştü.
- Kapı her dönüşü kesti: "turning sweep at (−8.0, −0.6)".

**Rampa koridoru (`drift_log3`, y = 0'dan geçen ölümcül olmayan bant, gerçek genişlik 3 m):**
- Araç geçit tarafındayken 2.2 / 2.0 / 2.4 m.
- Araç rampaya güneyden yaklaşırken 1.6 / 1.4 / 1.8 m'ye indi.
- Kenarlar her yandan ~0.7 m içeri kaydı.

**Konum hatası:** araç dururken 0.28 m. Dolgulu iz (0.97 m genişlik) 1.4 m'lik koridorda kenara değdi. Bu yüzden Nav2 aracın bulunduğu pozu çarpışma saydı (EXP_NAV_003'teki 1. katman).

**Sonuç:** kenar yayılması (konum kayması) dar alanlarda yalnız planı değil, aracın yerinden çıkmasını da kilitliyor. EXP_NAV_029/030'un hedeflediği sorunun aynısı.

**Seçenekler (sahibin kararı):**
- gerçek RTK GNSS profili (kaymanın kendisini azaltır);
- sürülmüş hücrelerin çevresini korumak (güvenlik zinciri değişikliği, ADR ve onay gerekir);
- yaşlandırılmış oylamanın hendek payını bozmayan bir sürümü (ayrı deney).
