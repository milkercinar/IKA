# EXP_COLOR_005: R17.4 boz-düzelt, montaj konumu hatasıyla (2° + 5 cm)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-04: "3b lidar renklendirmek için olan testlerin hepsini test et."

`HEMISPHERE_RGB_COLORIZATION.md` §3: "dış dönüşümü bilerek boz (ör. 2°, 5 cm), araçla düzelt".

- EXP_COLOR_002 yalnız dönme hatasıyla denedi.
- Burada her ön kamera hem 2° döndürülür, hem 5 cm kaydırılır. Eksenler tohumla rastgele seçilir.
- Ardından `calibrate.refine_rig` ile düzeltilir. Yöntem yalnız dönmeyi düzeltir; konum çizimden geldiği için 5 cm hata kalır.
- Soru: konum hatası renk doğruluğunu ne kadar bozuyor, ve dönme düzeltmesi bunu ne kadar telafi ediyor?

Kanıtladığı yalnız simülasyondur. Renk görünüştür.

## Hipotez (koşudan önce sabitlendi, 2026-12-04 ~19:05; sonra değişmez)

- Koşu: `yard3`, düzen A/B/C, tohum 7 ve 1–5. Hesap belirlenimli, her tohum bir kez.
- Ölçü: EXP_COLOR_002 deneme 4'ün renk ölçüsü.

1. **Düzeltme sonrası renk doğruluğu:** her düzende ve her tohumda ≥ gerçek kalibrasyon doğruluğu − 3 puan. EXP_COLOR_002 ölçüt 4 ile aynı pay.
2. **Yalnız yazılanlar, eşik yok:**
   - yalnız 5 cm konum hatasıyla doğruluk;
   - ikisi birlikte, düzeltmeden önce doğruluk;
   - kamera başına kalan açı. Bu, gerçek dönmeden farkı ölçer; konum hatasını telafi etmek için gerçekten sapabilir.
   - kalan konum hatası.

## Ortam

- Experiment ID: EXP_COLOR_005
- Tarih/saat: 2026-12-04 (gece)
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r17-camera-coverage` (koşu anındaki commit, `chain38.log`)
- Komut: `r17_trans_eval.py ~/ika_r18_runs/r17/yard3 ~/ika_r18_runs/r17/trans.json`
- Fiziksel donanım: yok.

## Sonuç

### Koşu (2026-12-04 19:03–19:05, commit `0ca08a6`) — **geçmedi**

Renk doğruluğu (%). Eşik: gerçek − 3 puan (A 96.1, B 96.1, C 96.5).

| Düzen | gerçek | tohum | yalnız 5 cm | 2° + 5 cm | düzeltme sonrası |
|---|---|---|---|---|---|
| A | 99.1 | 7 / 1 / 2 / 3 / 4 / 5 | 95.5 / 93.1 / 95.9 / 96.4 / 95.5 / 95.1 | 92.4 / 82.7 / 89.3 / 93.4 / 85.6 / 92.4 | 97.2 / 96.9 / 96.6 / 96.9 / **88.8** / **95.4** |
| B | 99.1 | 7 / 1 / 2 / 3 / 4 / 5 | 95.1 / 94.7 / 95.2 / 92.9 / 95.8 / 94.6 | 90.7 / 88.2 / 86.4 / 82.2 / 91.3 / 90.8 | **93.1** / 97.4 / 96.9 / **85.8** / **94.9** / 97.5 |
| C | 99.5 | 7 / 1 / 2 / 3 / 4 / 5 | 94.5 / 93.8 / 95.7 / 95.9 / 93.4 / 96.7 | 93.2 / 87.4 / 89.8 / 84.4 / 90.5 / 91.2 | **96.1** / **95.6** / 97.6 / 97.5 / 96.9 / 97.8 |

- Ölçüt 1 tutmadı. 18 koşunun 7'si eşiğin altında.
- Kamera başına kalan açı: balıkgözü ve halka kameralarında 0.25–1.9°. Köşe kameralarının çoğu 2.0°'de kaldı: gözlenemez sayılıp yerinde bırakıldı.

Tanı (keşif):
- **Konum hatası tek başına pahalı:** yalnız 5 cm kaydırma doğruluğu 3–6.5 puan düşürüyor.
  - Bu kameralar yakın zemini ve 1–2 m'deki nesneleri görüyor.
  - 1.5 m'de 5 cm yaklaşık 2°'lik paralaks demek.
  - Yalnız dönme düzeltilerek bu kapanamıyor. Dönme, konum hatasını ancak bir uzaklık için telafi eder.
- **Fotometrik keskinlik düştü:** konum yanlışken dayanak renkleri komşu kamerada tutarsız. Köşe kameraları "gözlenemez" eşiğinin altında kaldı ve oynatılmadı. Bu güvenli davranış, ama doğruluk kazandırmıyor.
- **Sonuç:** montaj konumu santimetre düzeyinde ölçülmeli (CAD ya da ölçüm), ya da yöntem konumu da düzeltmeli. Bir sonraki keşif: fotometrik adımda öteleme de serbest (paralaks, farklı uzaklıktaki noktalardan konum bilgisi verir); ayrıca 1 ve 2 cm hatada aynı ölçüm.

### Keşif: hata büyüklüğü ve 6 serbestlikli fotometrik (2026-12-04 ~19:15, eşiksiz; yöntem değiştirilmedi)

`refine_rig` ile düzeltme sonrası renk doğruluğu (%), 2° + X cm, tohum 7 ve 1–5:

| Düzen (gerçek) | 1 cm | 2 cm | 5 cm | 5 cm, gözlenemezler 6 serbestlikle |
|---|---|---|---|---|
| A (99.1) | 96.4–99.0 | 98.3–98.8 | 88.8–97.2 | 96.0–97.8 |
| B (99.1) | 98.5–99.1 | 98.3–98.8 | 85.8–97.5 | 96.7–97.6 |
| C (99.5) | 97.7–99.6 | 97.1–99.3 | 95.6–97.8 | 95.6–98.0 |

- 1 ve 2 cm hatada her koşu ölçüt 1'in payında kalıyor (gerçek − 3).
- 5 cm'de:
  - Dayanak olmayan kameralarda konumu da serbest bırakmak (6 serbestlikli fotometrik) B'yi payın içine alıyor.
  - C'de etkisi yok, çünkü C'nin bütün kameraları dayanak ve dayanakların konumu düzeltilmiyor.
- **Öneri:** gerçek tankta kamera montaj konumu ≤ 2 cm doğrulukla bilinmeli (CAD ya da ölçüm). Konum düzeltmesi yöntem için açık iş; dayanak kameralarda konumu neyin sabitleyeceği çözülmeli (LiDAR paralaksı, çok taramalı veri).
