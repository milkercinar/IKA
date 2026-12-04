# EXP_COLOR_006: R17.4 montaj konumu düzeltmesi (`refine_rig position=True`)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-04: "3b lidar renklendirmek için olan testlerin hepsini test et. Bütün bir yarım küre lidarı renklendirebilen sistemi bul."

EXP_COLOR_005 düştü: 5 cm montaj konum hatası, yalnız dönme düzelten `refine_rig` ile 3–6.5 doğruluk puanı kaybettiriyor (7/18 koşu payın dışında).

Bu deney, konumu da düzelten seçeneği sınar (`refine_rig(..., position=True)`):

- Dayanak kameralar, dönme sonucundan ikinci bir kenar araması yapar. Bu aramada konum da serbesttir (dönme ±1°, konum ±6 cm). Farklı derinlikteki kenarlar, konumu dönmeden ayırır.
- Diğer kameralar, dayanaklara karşı 6 serbestlikli fotometrik inceltme alır (konum adımları 2 / 1 / 0.5 / 0.25 cm, en çok ±10 cm).

Kanıtladığı yalnız simülasyondur. Renk görünüştür.

## Keşif (eşiksiz, yöntemi şekillendirdi; ölçüt sayılmaz)

Veri `yard3`, 2° + 5 cm, EXP_COLOR_005'in tohumları (7, 1–5); betikler `anchor6.py`, `combo6.py`.

- Yalnız dayanaklara 6 serbestlik:
  - C'de konum hatası 5 → 1–3.5 cm, doğruluk %95.6–97.8 → %97.1–98.6;
  - B ve A'da en kötü tohumlar (%86.8, %89.1) dayanak olmayan kameralardan kalıyor.
- İkisi birlikte: 18/18 payın içinde (C %97.1–99.5, B %97.9–98.6, A %96.9–98.6).
- 0 cm hatada (aynı tohumlar) konum seçeneği en çok 1.6 puan kaybettiriyor (C %99.6 → %97.9). Payın içinde ama gerileme.
- Sentetik birim test sahnesinde konum zayıf gözlenebilir: 0 cm hatada yan kamerayı 3.7 cm kaydırdı.
- Bu yüzden seçenek yalnız kullanıcının açtığı bir adım olarak önerilir; varsayılan değişmez.

## Hipotez (koşudan önce sabitlendi, 2026-12-04 ~20:30; sonra değişmez)

Koşu:

- Görülmemiş tohumlar 11–16, her biri bir kez (hesap belirlenimli).
- Ölçü EXP_COLOR_002 deneme 4'ün renk ölçüsü; pay EXP_COLOR_002 ölçüt 4 ile aynı.

Ölçütler:

1. (a) `yard3`, 2° + 5 cm, `--position`: her düzende ve tohumda renk doğruluğu ≥ gerçek kalibrasyon doğruluğu − 3 puan.
2. (b) `yard3`, 2° + 2 cm, `--position`: aynı ölçüt.
3. (c) `yard3`, 2° + 0 cm, `--position` (zarar sınırı): aynı ölçüt.
4. (d) Görülmemiş sürüş sahnesi `dde6_{A,B,C}`, 2° + 5 cm, `--position`:
   - tohum başına, gözlenebilir kameraların konum hatası medyanı alınır; bu medyanların medyanı ≤ 3.0 cm;
   - her tohumda gözlenebilir kameraların açı hatası medyanı ≤ 1.0°.

Yalnız yazılanlar, eşik yok:

- (a)'nın aynı tohumlarla `--position` kapalı karşılığı;
- (b) ve (c)'de `--position` kapalı fark.

Karar kuralı:

- 1–4 hepsi geçerse konum düzeltmesi isteğe bağlı bir kalibrasyon adımı olarak sunulur (arayüz düğmesi / `position=True`). Varsayılan değişmez.
- Biri düşerse benimsenmez; sonuç kaydedilir. Montajın ≤ 2 cm bilinmesi gereksinimi her durumda kalır.

## Ortam

- Experiment ID: EXP_COLOR_006
- Tarih/saat: 2026-12-04 (gece)
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r17-camera-coverage` (koşu anındaki commit, `~/ika_r18_runs/night/chain39.log`)
- Komutlar:
  - `r17_trans_eval.py ~/ika_r18_runs/r17/yard3 OUT --seeds 11,12,13,14,15,16 --cm {5,2,0} [--position]`;
  - `r17_refine_eval.py ~/ika_r18_runs/r17/dde6_{A_7,B_5,C_4}_units OUT --seeds 11,12,13,14,15,16 --cm 5 --position`.
- Fiziksel donanım: yok.

## Sonuç

@@R@@
