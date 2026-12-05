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
