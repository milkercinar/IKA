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

## Sonuç (2026-12-07 03:05, Oğuzhan Elmas)

**GEÇTİ: 4/4 koşu B1–B9'un hepsini sağladı.** Varsayılan `--max-dt` 0.8 oldu (`r17_live_colorize.py`) ve `develop`'a girdi.

Koşular 02:46–02:58 arasında, `ea370eb` üstünde. Çıktı `~/ika_r18_runs/color016/`.

| Koşu | süre s | medyan | p10 | en düşük | <0.80 payı | dilim min | yoğun | hız /s | eksik set |
|---|---|---|---|---|---|---|---|---|---|
| pürüzlü | 87.0 | 0.945 | 0.941 | 0.933 | 0.000 | 0.898 | 38.5× | 0.97 | 0 |
| kayalık | 87.6 | 0.954 | 0.951 | 0.948 | 0.000 | 0.931 | 37.9× | 0.90 | 0 |
| merdiven | 87.8 | 0.965 | 0.959 | 0.949 | 0.000 | 0.944 | 36.0× | 0.89 | 0 |
| hendek | 86.4 | 1.000 | 0.970 | 0.948 | 0.000 | 0.999 | 230.8× | 0.71 | 0 |

**Ölçütler:**
- B8 (eksik setle boyama, 4 koşu toplamı) **0** (≤ 3).
- B9 (en düşük tarama kapsamı) **0.933–0.949** (≥ 0.5).

**EXP_COLOR_015 ile karşılaştırma (aynı betik, `color_eval.py`):**
- Eksik setle boyama: 12 → 0. Ön kayıtta "11" yazılmıştı; aynı betikle yeniden sayınca 4+4+4+0 = 12 çıktı. Eşiği etkilemiyor.
- En düşük kapsam:
  - pürüzlü 0.785 → 0.933;
  - kayalık 0.799 → 0.948;
  - merdiven 0.000 → 0.949.
- 0.80 altı pay: 0.014–0.038 → 0.
- Medyanlar aynı ya da biraz yüksek (+0.001…+0.006).
- Hendek yoğunluk oranı 38× → 231×: tek koşu, bilgi; nedeni incelenmedi.

**Sınır:**
- Renk konum doğruluğu canlı ölçülmedi. 0.8 s'de telafinin doğru kaldığı, EXP_COLOR_012'deki telafili/telafisiz sürüş karşılaştırmasına dayanan bir varsayımdır.
- Gerçek kamerada kare düşme oranı bilinmiyor; değer kurulumda yeniden denenmeli.
- Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz.
