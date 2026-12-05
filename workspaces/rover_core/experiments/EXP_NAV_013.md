# EXP_NAV_013 — Dar geçit, aday P14 (yerinde dönüş eşiği 0.2 rad): yalnız pilot, aday düşürüldü

## Deney Başlığı

Dar geçitte dönüş girişini hizalamak için RPP `rotate_to_heading_min_angle` 0.6 → 0.2 rad (aday P14) — pilot.

- Durum: PİLOT (sayılmaz). Sayılan koşu ön kaydı yapılmadı, çünkü pilot adayı eledi.
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-05 gece, onaysız çalışma talimatı.
- Mod: `SIMULATION_ONLY`. Fiziksel hareket yok.
- Dal: `feature/nav-gaps-p14` `3197222` (IKA-wt-night). P13 (`feature/nav-gaps-p13`) üstüne tek satır: `nav2_simulation.yaml` `rotate_to_heading_min_angle: 0.2`.

## Neden

EXP_NAV_009 ve EXP_NAV_012'de düşen koşuların bir kısmı dönüş ayağında geçidin doğu ağzında (x ≈ 150.2) kaldı. Araç geçide yolla arasında 34°'ye kadar açıyla, hizasız giriyordu. Fikir: 11°'nin üstündeki her sapmada önce yerinde dönüp yola hizalanmak.

## Pilot (zincir `chain71`, 2026-12-05 21:51–22:06, çıktı `~/ika_r18_runs/nav013p/`)

| Koşu | Gidiş | Dönüş | Haritada açıklık (gidiş/dönüş) | En küçük gövde–duvar boşluğu |
|---|---|---|---|---|
| o150 #1 | **düştü**: (147.65, 286.28), batı ağzında | — | 1.30 / 1.30 | 0.32 m |
| o150 #2 | **düştü**: (147.74, 286.24), batı ağzında | — | 1.30 / 1.30 | 0.31 m |
| o150 #3 | geçti | **düştü**: (150.26, 285.72), doğu ağzında | 1.20 / 1.20 | 0.27 m |
| w150 #1 | geçti | geçti | 1.30 / 1.30 | 0.27 m |
| w150 #2 | geçti | geçti | 1.30 / 1.30 | 0.27 m |
| w150 #3 | geçti | geçti | 1.30 / 1.10 | 0.25 m |

Duvar teması 0.

**o150 0/3.** P13 o150'de 1/3 almıştı ve gidişte hiç düşmemişti.

- Düşüş biçimi: araç ağızda yerinde sağa sola döndü. Yönelim 0.4 → 1.31 → −0.45 rad salındı.
- RPP her dönüşte "collision ahead" verdi; sonunda "Controller patience exceeded" ile durum 6.
- Kaydırılmış (o) şeritte yol ağza yanlamasına geliyor.
- Eşik 0.2 rad olunca araç ağzın dibinde dönmeye başlıyor. Dolgulu gövde (0.972 m) 1.30 m açıklıkta dönerken duvar maliyetine değiyor.

**w150 3/3.** Dönüşte açıklık 1.10 m'ye düşen koşu da geçti. Düz şeritte hizalı giriş işe yarıyor.

## Karar

- P14 benimsenmez ve sayılan koşusu yapılmaz.
- Düz şeritteki kazanç, kaydırılmış şeritteki kayıptan küçük. Değişiklik bütün sürüşü etkiliyor (yerinde dönüş her yerde sıklaşır).
- Kod `feature/nav-gaps-p14`'te kalır.

## Öğrenilen

- Dar geçitte sorun iki parçalı:
  - haritadaki açıklığın 0.1 m'lik nicemlenmesi (EXP_NAV_010–012);
  - ağza yaklaşırken hizalanmanın ağzın **önünde** yapılması gerekmesi. Ağzın dibinde yerinde dönmek duvara çok yakın.
- Sonraki aday için olası yollar (koşulmadı, karar Oğuzhan'ın):
  - Ayak izini bilen planlayıcı (Smac Hybrid-A*/State Lattice): ağza hizalı yaklaşan yol üretir. Büyük değişiklik; tüm gezinme gerilemeleri gerekir.
  - Geçide özel ara hedef: ağzın ~1 m önüne hizalı poz. Görev/davranış katmanında, güvenlik zinciri dışında.

## Ek: aday P15 pilotu (Smac Hybrid-A*; zincir `chain73`, 2026-12-05 22:09–22:26, çıktı `~/ika_r18_runs/nav014p/`)

- Dal: `feature/nav-gaps-p15` `8e8e0a4`. P13 + global planlayıcı `SmacPlanner2D` yerine `SmacPlannerHybrid`:
  - DUBIN;
  - 72 açı;
  - en küçük dönüş yarıçapı 0.4 m;
  - dolgulu ayak izi her pozda denetleniyor.
- RPP ayarları develop'takiyle aynı (`rotate_to_heading_min_angle` 0.6).

| Koşu | Gidiş | Dönüş | Haritada açıklık | En küçük gövde–duvar boşluğu |
|---|---|---|---|---|
| o150 #1 | geçti | **düştü**: (150.10, 286.23) | 1.30 / 1.30 | 0.26 m |
| o150 #2 | geçti | geçti | 1.30 / 1.30 | 0.20 m |
| o150 #3 | geçti | geçti | 1.30 / 1.30 | **0.15 m** |
| w150 #1 | geçti | geçti | 1.30 / 1.30 | 0.31 m |
| w150 #2 | geçti | **düştü**: (150.37, 250.40) | 1.30 / 1.20 | 0.21 m |
| w150 #3 | geçti | geçti | 1.30 / 1.20 | 0.28 m |

**Sonuç: 4/6, temas 0.**

- Gidiş ayağı 6/6 geçti.
- İki düşüş de dönüşte, doğu ağzında (x 150.1–150.4). Bu, P8/P12/P13'teki düşüşlerin aynısı.
- o150 #3'te gövde duvara 0.15 m'ye kadar yaklaştı; önceki adayların en küçüğü 0.20 m.

**Yorum:**

- P15, P13'ün sayılan sonucundan (5/9: o150 1/3, w150 2/4) ayırt edilemiyor.
- P12 (8/9) ile P13 (5/9) arasında gezinmeyi etkileyen bir fark yok (P13 yalnız damga eşliyor). Bu yüzden koşudan koşuya dağılım büyük görünüyor: 1.5 m geçitte gerçek başarı oranı ≈ %60–80.
- 6 koşuluk pilot adayları ayırmaya yetmiyor.

**Karar:**

- P15 için sayılan koşu yapılmaz; kod `feature/nav-gaps-p15`'te kalır.
- Asıl sorun dönüş ayağında doğu ağzında kalmak. Bunu ayrıştırmadan yeni aday denemek verimsiz.
- Sonraki adım (Oğuzhan'a soru): 1.5 m geçit bir gereksinim mi, yoksa zarf 1.8 m mi? 1.8 m geçit bütün adaylarda geçti (w180).

## Ek 2: aday P16 pilotu (geri çekilme 0.8 m, 40 s; zincir `chain75`, 2026-12-05 22:29–22:48, çıktı `~/ika_r18_runs/nav016p/`)

- Dal: `feature/nav-gaps-p16` `32c3185`. P15 + operatör hedefi ağacında `BackUp backup_dist="0.80" time_allowance="40"` (önce 0.30 m, 10 s).
- **Sonuç: 2/6** (o150 1/3, w150 1/3), temas 0.
- Bütün düşüşler dönüşte, doğu ağzında (x 150.06–150.33).
- Geri çekilmeler artık çoğunlukla tamamlanıyor; yeniden yaklaşma yine aynı yerde kalıyor.
- 6 koşunun 5'inde dönüşte haritadaki açıklık 1.20 m.
- **P16 düşürüldü.**

## Bulgu: dönüş başarısı haritadaki açıklığa bağlı

1.5 m şeritlerde (w150, o150) dönüş ayağı. Kaynak: EXP_NAV_011/012 ve bu dosyadaki pilotlar, toplam 32 koşu.

| Dönüşte haritada açıklık | Geçti | Düştü | Başarı |
|---|---|---|---|
| 1.30 m | 15 | 3 | %83 |
| 1.20 m | 6 | 7 | %46 |
| 1.10 m | 1 | 0 | — |

- Gidişte açıklık çoğunlukla 1.30 m.
- Dönüşte duvar bir hücre (0.1 m) büyüyor: hem geçide doğru hem doğuya. Örnek `nav016p/grids_p_w150_2`: kuzey duvarın ucu 250.75'ten 250.65'e iniyor; doğu yüzü 149.15'ten 149.25'e çıkıyor.
- Olası nedenler:
  - farklı bakış açısından gelen duvar noktaları;
  - iki ayak arasındaki küçük konum kayması (izde en büyük harita konum hatası 0.07 m).
- Sonraki tanı (`chain78`, `feature/nav-gaps-p13-diag2`): ızgara kaydına `/mapping/map` (yalnız engel bandı) eklendi. Daralmanın engel kuralından mı, basamak/gölge kuralından mı geldiği ayrılacak.
- Harita kuralı değişikliği güvenlik zinciridir; aday çıkarsa Oğuzhan onayı gerekir.

## Ek 3: daralma tanısı (zincir `chain78`, 2026-12-05 22:51–23:02, `feature/nav-gaps-p13-diag2` `0609bee`, çıktı `~/ika_r18_runs/nav013d/`)

P13 + ızgara kaydında `/mapping/map` (yalnız engel bandı). w150 ×3, o150 ×2.

- **Dönüş sonucu:** w150 3/3. o150 #1 dönüşte düştü. o150 #2'de dönüş geçti, test ise başka bir adımda düştü.
- **Dönüşte açıklık:** w150 #1 ve o150 #1'de 1.20 m, diğerlerinde 1.30 m.
- **Daralan hücreler:**
  - Gidişte açık olan, dönüşte kapanan hücreler `/mapping/map`'te de 100 (engel).
  - w150 #1: 249.3–249.4 sırası. o150 #1: 286.6–286.7 sırası. Ayrıca duvarın doğu yüzünde 149.2–149.3 sütunu.
  - Yani daralma basamak ya da gölge kuralından değil, **engel bandının alt hücre kuralından** (`refine_obstacles`) geliyor.
- **Kural:** alt hücre, bant dönüşü ≥ 3 taramaya ulaşınca kalıcı olarak kapanıyor. Büyük hücrelerde ise oran oylaması var: dönüş, hücreyi gören taramaların ≥ %30'unda olmalı.
- **Aday P17** (`feature/nav-gaps-p17` `201a61d`): alt hücrelere de aynı oylama (`obstacle_refine_ratio: true`).
  - Birim testi eklendi; `rover_navigation` 54/54.
  - Pilot `chain79`.
  - Harita kuralı = güvenlik zinciri; Oğuzhan onayı olmadan `develop`'a girmez.

## Ek 4: aday P17 pilotu (alt hücre oylaması; zincir `chain79`, 2026-12-05 23:14–23:30, çıktı `~/ika_r18_runs/nav017p/`)

| Koşu | Gidiş | Dönüş | Haritada açıklık (gidiş/dönüş) | En küçük gövde–duvar boşluğu |
|---|---|---|---|---|
| o150 #1 | geçti | **düştü**: (150.21, 285.70) | 1.40 / 1.30 | 0.20 m |
| o150 #2 | geçti | **düştü**: (150.04, 285.76) | 1.40 / 1.30 | 0.20 m |
| o150 #3 | geçti | **düştü**: (150.31, 285.82) | 1.40 / 1.10 | 0.21 m |
| w150 #1–3 | 3/3 | 3/3 | 1.30 / 1.30 (üçü de) | 0.26–0.33 m |

Temas 0.

**Bulgular:**

- **Daralma w150'de giderildi:** dönüşte açıklık üç koşuda da 1.30 m kaldı; P13 ve öncekilerde w150'nin çoğunda 1.20 m'ye düşüyordu. o150 gidişinde açıklık 1.40 m.
- **o150 dönüşü 0/3:** açıklık 1.30 m olduğu halde araç ağza merkezin 0.2–0.3 m güneyinden geliyor (y 285.70–285.82, geçit merkezi 286.0).
- **Geometri:** şerit sonu (154.7, 284.1), geçit merkezi (149.6, 286). 2D planlayıcının yolu 5 m'de 2 m yan kayarak ağza ≈ 20° açıyla giriyor.
  - Dolgulu iz (0.972 × 1.7 m) 20°'de ≈ 0.972·cos 20° + 1.7·sin 20° ≈ 1.49 m genişlik ister; harita açıklığı 1.30 m.
  - Smac 2D yalnız merkez maliyetine bakıyor, ayak izinin yönüne bakmıyor. Hybrid-A* (P15) bakıyor; P15'te gidiş 6/6 idi.
- **Aday P18** = P17 + P15 (`feature/nav-gaps-p18` `6b2e72c`). Pilot `chain81`.

## Ek 5: aday P18 pilotu, 12 koşu (P17 + Hybrid-A*; zincirler `chain81` 23:44–23:59 ve `chain82` 23:59–00:15, çıktı `~/ika_r18_runs/nav018p/`, `nav018q/`)

| Seri | o150 | w150 | Düşüşler |
|---|---|---|---|
| 1 | 2/3 | 1/3 | o150 #2 gidişte batı ağzı (147.57); w150 #2 geçidi geçti ama hedefe 0.67 m (> 0.6); w150 #3 dönüşte geçidin içinde (148.48) |
| 2 | 2/3 | 2/3 | o150 #2 dönüşte doğu ağzı (149.86, açıklık 1.30); w150 #1 dönüşte doğu ağzı (150.11, açıklık 1.30) |
| **Toplam** | **4/6** | **3/6** | **7/12 (%58)**, temas 0 |

- **Açıklık:** dönüşte 12 koşunun 9'unda 1.30–1.40 m kaldı (P17 etkisi). Buna rağmen 1.30 m'de de doğu ağzında düşüş var.
- **Hedef sapması:** w150 #2'deki 0.67 m'lik hedef sapması Hybrid-A*'ın `tolerance: 0.5` ayarından olabilir; 2D'de aynı değer bu sorunu çıkarmamıştı.
- **Yerel harita:** w150 #3'te yerel haritada duvar köşesi geçide 0.15–0.25 m taşmış görünüyor. Bu, kaydın odom çerçevesini başlangıçla aynı sayan çözümlemeden; odom kayması kaydedilmediği için doğrulanmadı.

## Genel sonuç (EXP_NAV_009–013, 2026-12-05/06 gecesi)

- Denenen adaylar: P8, P11–P18. 1.5 m geçitte hiçbiri ön kayıtlı ≥ 8/9'u güvenilir biçimde vermiyor. Pilotlarda başarı ≈ %50–80, koşudan koşuya dağılım büyük.
- Fiziksel pay küçük:
  - dolgulu iz 0.972 m; 1.5 m geçit haritada 1.30 m. Her yanda 0.16 m.
  - Harita hücresi 0.1 m, harita konum hatası ≤ 0.08 m, RPP izleme hatası birkaç cm.
  - Kaydırılmış şeritte açılı yaklaşım (2D planlayıcı) bu payı tüketiyor.
- **İyileştiren iki değişiklik** (ikisi de güvenlik zinciri ya da gezinme davranışı, `develop`'ta değil):
  - P17: alt hücre oylaması, dönüşteki 0.1 m daralmayı büyük ölçüde gideriyor.
  - P15/P18: Hybrid-A*, gidişte ağza hizalı giriş.
- **Oğuzhan'ın kararı gereken seçenekler:**
  1. 1.5 m geçidi "en iyi çaba" kabul etmek: araç dener; geçemezse nedenini bildirerek vazgeçer (bugünkü davranış). Güvenilir zarf 1.8 m: w180 bütün adaylarda ve `develop`'ta geçti.
  2. Güvenlik payını küçültmek: `footprint_padding` 0.1 → 0.05 m. Aynı anda `rover_vehicle` ön durdurma bölgesi de değişmeli (EXP_SURVEY_003 kilitlenmesi). Her yanda +0.05 m kazanılır. Fiziksel araç ölçüsü doğrulanmadan önerilmez.
  3. P17'yi (`obstacle_refine_ratio`) tek başına benimsemek için sayılan deney. Haritanın gereksiz daralmasını gideriyor; ama alt hücre engel kuralı gevşiyor, yani güvenlik zinciri.
- Bu gece başka aday denenmeyecek.
