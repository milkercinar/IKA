# EXP_COLOR_016: Canlı renklendirme, C2q, `--max-dt` 0.4 → 0.8 s (hareket telafili)

## Deney Başlığı

EXP_COLOR_015 geçti; kalan kusurlar:
- koşu başına 0–4 "eksik setle boyama" (4 koşuda toplam 11);
- merdivende bir taramanın 1/10 yüzle 0.0 kapsanması (61.3 s).

**Neden:**
- Sim kameraları 2 Hz yayın yapıyor; bir kare düşünce en yakın kare 0.5–0.7 s uzakta kalıyor (günlükteki eksik yüz yaşları: 0.5, −0.6, −0.7 s).
- Renklendirici kamerayı odometriyle zaten tarama anına taşıyor (`drive.compensated`, `odom → base_link`). Bu yüzden zaman farkı renk konumunu sahne durağanken bozmamalı.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-06.
- Dayanak: "senle en son konuştuğumuz gibi lidar konumu ve kameraların konumu ona göre. sabaha kadar otonomiyi, lidar renklendirmeyi en iyi duruma getir." (19:05).
- **LiDAR konumu tasarım değeri olarak benimsendi** (ölçülmüş değil). Tankın ön üstünde dik plaka, `base_link` (0.68, 0, 0.466) m, kubbe öne. Kameralar C2q. Kurulumda ≤ 2 cm ölçümle doğrulanacak.
- Mod: `SIMULATION_ONLY`. Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz. `/sim/r17/*` yalnız sim gösterim konuları.

## Hipotez (koşudan önce sabit, 2026-12-06 19:20; sonra değişmez)

**Tek değişken:** `--max-dt` 0.8 s (`R17_COLOR_ARGS="--max-dt 0.8"`). Kod, düzen, rig ve tampon EXP_COLOR_015 ile aynı. Tampon `--scan-buffer` + `--max-dt` ile kendiliğinden 3.8 s olur.

**Kurulum** EXP_COLOR_015 ile **aynı**:
- C2q, rig `--scale 1.0 --rate 2`, 90 sim s.
- 4 başlangıç: pürüzlü `137,150`, kayalık `-40,40`, merdiven `15,-35`, hendek `137,44`.

**Ölçütler, her koşuda:**
- B1 süre ≥ 81 s;
- B2 medyan ≥ 0.93;
- B3 p10 ≥ 0.90;
- B4 0.80 altı pay ≤ 0.05;
- B5 dilim medyanlarının en küçüğü ≥ 0.88;
- B6 yoğun ≥ 10×;
- B7 hız ≥ 0.5 / sim s.

**Mekanizma (yeni, eşikli):**
- B8: 4 koşuda toplam "eksik setle boyama" **≤ 3** (EXP_COLOR_015: 11);
- B9: her koşuda en düşük tarama kapsamı **≥ 0.5** (EXP_COLOR_015 merdiven: 0.0).

**Bilgi (eşik değil):**
- B2–B5'in EXP_COLOR_015'e göre değişimi;
- eksik yüzlerin görüntü yaşı.
- Renk konum doğruluğu canlı ölçülmüyor. Telafinin 0.8 s'de doğru kaldığı varsayımı, EXP_COLOR_012'nin telafili/telafisiz sürüş karşılaştırmasına dayanıyor. Bu deneyin sınırıdır.

**Karar:**
- 4 koşu da B1–B9'u geçerse `r17_live_colorize.py` varsayılan `--max-dt` 0.8 olur ve `develop`'a girer.
- Biri düşerse alınmaz, neden yazılır.

## Ortam

- Kod `develop` (`r17_live_colorize.py` EXP_COLOR_015 hâli). Çalışma kopyası `IKA-wt-roll`, `origin/develop`'a alınıp tam derlenir.
- Zincir `~/ika_r18_runs/night/chain94.sh`. EXP_RELEASE_006'dan sonra, EXP_NAV_017'den önce koşar (tek Gazebo); çıktı `~/ika_r18_runs/color016/`.

## Sonuç

(koşu sonrası)
