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
