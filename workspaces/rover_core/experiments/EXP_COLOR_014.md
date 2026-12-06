# EXP_COLOR_014: Canlı renklendirme, montaj düzeni C2q (kablo soketi LiDAR'a doğru)

## Deney Başlığı

Oğuzhan'ın montaj kararı (2026-12-06):

- "eskisi gibi devam edelim" (2 × IMX219-200);
- soket LiDAR'a doğru: "kameraların kabloları ve lidarın kablolarını tek bir yerden tankın içine sokmayı düşünüyoruz".

Düzen C2q: kameralar LiDAR plakasında, ±8 cm, aynı yükseklik, ±45° yaw, 90° döndürülmüş (`r17_camera_layouts.yaml`, `R17_CAMERA_BRINGUP.md` §0.1). Bu deney C2q'yu C2f'nin geçtiği eşiklerle sınar.

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-06.
- Mod: `SIMULATION_ONLY`. Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz. `/sim/r17/*` yalnız sim gösterim konuları.

## Hipotez (koşudan önce sabit, 2026-12-06; sonra değişmez)

Kurulum, ölçüm ve eşikler EXP_COLOR_013 ile **aynı**; yalnız düzen farklı:

- C2q, rig `--scale 1.0 --rate 2`, 90 sim s.
- 4 başlangıç: pürüzlü `137,150`, kayalık `-40,40`, merdiven `15,-35`, hendek `137,44`.
- Ölçütler, her koşuda:
  - B1 süre ≥ 81 s;
  - B2 medyan ≥ 0.93;
  - B3 p10 ≥ 0.90;
  - B4 0.80 altı pay ≤ 0.05;
  - B5 dilim medyanlarının en küçüğü ≥ 0.88;
  - B6 yoğun ≥ 10×;
  - B7 hız ≥ 0.5 / sim s.

**Pilotlar** (sayılmaz, bu kayıttan önce): pürüzlü ve kayalık (`~/ika_r18_runs/color015p`, `color015d`); C2p pilotları `color014p`.

**Karar:** 4 koşu da B1–B7'yi geçerse C2q, C2f yerine simde doğrulanmış montaj önerisi olur. Doğruluk (renk eşleşmesi) aynı mercek ve kalibrasyon yoluyla EXP_COLOR_012 A'dan devralınır; bu deney yeniden ölçmez.

## Ortam

- Kod `feature/r17-live-c2` `cdeaad0`: yalnız eksik yüz setini tek tek kaydeden günlük satırı eklendi; davranış `99f6a32` ile aynı.
- Zincir `chain88` (EXP_NAV_014'ten sonra, tek Gazebo); çıktı `~/ika_r18_runs/color014/`.

## Sonuç — GEÇMEDİ (zincir `chain88`, 2026-12-06 14:21–14:32, kod `cdeaad0`)

| Koşu | B1 süre | B2 medyan | B3 p10 | B4 < 0.80 payı | B5 dilim min | B6 yoğun | B7 hız | Durum |
|---|---|---|---|---|---|---|---|---|
| pürüzlü (137, 150) | 86.1 s | 0.944 | 0.939 | 0.026 | 0.908 | 38.8× | 0.87 | geçti |
| kayalık (−40, 40) | 84.7 s | 0.953 | 0.949 | **0.055** | 0.927 | 38.3× | 0.85 | **düştü (B4)** |
| merdiven (15, −35) | 87.5 s | 0.967 | 0.958 | 0.015 | 0.944 | 35.7× | 0.75 | geçti |
| hendek (137, 44) | 85.5 s | 1.000 | 0.966 | 0.000 | 1.000 | 29.4× | **0.29** | **düştü (B7)** |

Gerçek zaman oranı 0.68–0.71; eşleşmeyen tarama 2–3.

**Kayalık B4: neden bulundu.** Kayalıkta 4/73 tarama 0.80 altında (0.80, 0.42, 0.37, 0.00). Hepsi "eksik setle boyama". `cdeaad0` günlük satırı eksik yüzlerin görüntü yaşını veriyor: **−0.5 ile −0.7 s**. Yani o kameranın elinde yalnız taramadan *sonraki* kareler var; taramanın zamanına uyan kare çoktan silinmiş. Renklendirici her yüzden yalnız son **3** kareyi tutuyor (`images[name][-3:]`, ~1.5 s). Bir tarama ~1–2 s sürünce sıradaki taramanın kareleri tampondan düşüyor. Önceki "sıfır kapsama" taramalarının nedeni de bu (C2f ve C2p kayalık).

**Hendek B7: hız.** 26 tarama, 0.29/sim s (C2f'de aynı yerde 0.68). Günlükte "geç yüz bekleme" 8; taramalar bekleme yüzünden atlanıyor. Aynı tampon sorununa bağlı olabilir; ayrıca ölçülmedi.

**Karar (ön kayda göre):** GEÇMEDİ. C2q simde "doğrulanmış montaj önerisi" olmadı. C2f'nin kararı (EXP_COLOR_013) yerinde kalır. Geometrik kapsama C2q'da C2f kadar iyi (pürüzlü/merdiven/hendek medyanları ≥ 0.94). Düşüşler montajdan değil renklendiricinin kare tamponundan geliyor.

**Sonraki:** tek değişken: kare tamponunu kare sayısından zamana çevirmek (`--scan-buffer` + `--max-dt` kadar tutmak), sonra C2q ile aynı 4 başlangıç (EXP_COLOR_015).
