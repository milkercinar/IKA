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

@@R@@
