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
