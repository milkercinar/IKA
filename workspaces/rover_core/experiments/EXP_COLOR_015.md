# EXP_COLOR_015: Canlı renklendirme, C2q, zamana göre kare tamponu

## Deney Başlığı

EXP_COLOR_014 (C2q) kayalıkta B4 (0.055) ve hendekte B7 (0.29) ile düştü. Günlük satırı nedeni gösterdi: renklendirici her yüzden yalnız son 3 kareyi tutuyor. Geride kalınca taramanın zamanına uyan kare silinmiş oluyor (eksik yüzlerin görüntü yaşı −0.5…−0.7 s).

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-06.
- Mod: `SIMULATION_ONLY`. Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz. `/sim/r17/*` yalnız sim gösterim konuları.

## Hipotez (koşudan önce sabit, 2026-12-06; sonra değişmez)

**Tek değişken:** kare tamponu. Her yüz, en yeni karesinden geriye `--scan-buffer` + `--max-dt` (3.0 + 0.4 = 3.4 s) içindeki bütün kareleri tutar. Başka hiçbir şey değişmez.

Kurulum, ölçüm ve eşikler EXP_COLOR_013/014 ile **aynı**:

- C2q, rig `--scale 1.0 --rate 2`, 90 sim s.
- 4 başlangıç: pürüzlü `137,150`, kayalık `-40,40`, merdiven `15,-35`, hendek `137,44`.
- Ölçütler, her koşuda: B1 süre ≥ 81 s; B2 medyan ≥ 0.93; B3 p10 ≥ 0.90; B4 0.80 altı pay ≤ 0.05; B5 dilim medyanlarının en küçüğü ≥ 0.88; B6 yoğun ≥ 10×; B7 hız ≥ 0.5 / sim s.
- Bilgi (eşik değil): "eksik setle boyama" sayısı ve eksik yüzlerin görüntü yaşı; bellek (renklendirici RSS, `/proc` ile ölçülebilirse).

**Karar:** 4 koşu da B1–B7'yi geçerse düzeltme `develop`'a girer ve C2q simde doğrulanmış montaj önerisi olur. Biri düşerse düzeltme alınmaz, neden yazılır.

## Ortam

- Kod `feature/r17-image-buffer` `8daf2c4` (develop + tek düzeltme). Çalışma kopyası `IKA-wt-roll`.
- Zincir `~/ika_r18_runs/night/chain89.sh` (tek Gazebo); çıktı `~/ika_r18_runs/color015/`.

## Sapma — deneme 1 altyapı arızası (sayılmaz)

- `chain89` (14:44–15:17): 4 başlangıcın dördünde de `r17_live_eval.sh` 180 s'de "ready=0" verdi; renklendirici ve ölçüm hiç başlamadı, veri yok.
- Gazebo, 18 köprü ve 10 render kamerası EXP_COLOR_014 ile aynı açıldı (`launch.log`, `rig.yaml` birebir). Hazır olma denetimi `ros2 topic echo --once` ile yapılıyor; en olası neden 14:21'den beri açık kalan ROS 2 daemon'ın konu keşfi. Kod değişikliğiyle ilgisi yok: düzeltme yalnız renklendiricide, renklendirici hiç başlamadı.
- Çıktı `~/ika_r18_runs/color015_infra1/` olarak saklandı. Aynı ön kayıtla yeniden koşu: `chain91` (EXP_NAV_015'ten sonra, önce `ros2 daemon stop`), çıktı `~/ika_r18_runs/color015/`. Eşikler ve kurulum değişmez.

## Sonuç — GEÇTİ (deneme 2, zincir `chain91`, 2026-12-06 15:45–15:56, kod `8daf2c4`)

| Koşu | B1 süre | B2 medyan | B3 p10 | B4 < 0.80 payı | B5 dilim min | B6 yoğun | B7 hız | Durum |
|---|---|---|---|---|---|---|---|---|
| pürüzlü (137, 150) | 86.3 s | 0.941 | 0.937 | 0.038 | 0.912 | 38.7× | 0.89 | GEÇTİ |
| kayalık (−40, 40) | 85.5 s | 0.953 | 0.949 | 0.014 | 0.929 | 38.2× | 0.84 | GEÇTİ |
| merdiven (15, −35) | 84.8 s | 0.959 | 0.956 | 0.015 | 0.938 | 36.3× | 0.79 | GEÇTİ |
| hendek (137, 44) | 86.3 s | 1.000 | 0.970 | 0.000 | 1.000 | 38.0× | **0.68** | GEÇTİ |

Gerçek zaman oranı 0.66–0.69; eşleşmeyen tarama 2–3.

**Karşılaştırma (EXP_COLOR_014, aynı düzen, son 3 kare):**

- kayalık B4 0.055 → **0.014**;
- hendek B7 0.29 → **0.68** (60 tarama, eskiden 26).

Kalanlar (eşiğin içinde, kayıt için):

- Koşu başına 3–4 "eksik setle boyama". Eksik yüzlerin yaşı yine ±0.5–0.7 s.
- Artık neden tampon değil: 2 Hz'de kareler 0.5 s arayla geliyor. `sensor_data` QoS'ta bir kare düşünce en yakın kare `--max-dt` 0.4 s dışında kalıyor.
- Merdivende bir tarama (61.3 s) 1/10 yüzle 0.0 kapsandı.
- Seçenek (koşulmadı): kamera hızı 2 Hz'den yükseltmek ya da sürüş telafisiyle `--max-dt`'yi 0.6 s'ye açmak.

**Karar (ön kayda göre):** GEÇTİ.

- Düzeltme `develop`'a girdi.
- **C2q** (2 × IMX219-200, LiDAR plakasında ±8 cm, ±45°, soket LiDAR'a doğru) simde doğrulanmış montaj önerisi oldu; C2f'nin yerini alır.
- Ölçüm bu masaüstünde yapıldı; Jetson Orin NX'te ölçülmedi.
