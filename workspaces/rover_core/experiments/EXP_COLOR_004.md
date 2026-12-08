# EXP_COLOR_004: R17.2 tek kamerada R15 renklendiricisiyle karşılaştırma

## Deney Başlığı

Oğuzhan Elmas, 2026-12-04: "3b lidar renklendirmek için olan testlerin hepsini test et."

`HEMISPHERE_RGB_COLORIZATION.md` R17.2 maddesi: tek kamerada R15 ile karşılaştırma.

- R15: İlker'in ön kamera renklendiricisi, `rover_perception.colorize`.
  - Yalnız okunur ve düğüm varsayılanlarıyla çağrılır: en az derinlik 0.1 m, 4 px hücre, 0.2 m + %5 tolerans, en yakın piksel.
  - Kodu değiştirilmez.
- R17: `rover_colorization`. Kamera başına derinlik tamponu ve iki doğrusal örnekleme kullanır.
- Ortak koşullar:
  - Aynı çekim: `yard3`.
  - Aynı kamera: C düzeninin `front` kamerası (iğne deliği, 100° × 70°).
  - Aynı noktalar.
  - Gerçek kalibrasyon.
  - Aynı ölçü: renk sınıfı, zemin bandı hariç. Sınıf renkleri ikisi için de R17 boyamasından alınır.

Kanıtladığı yalnız simülasyondur (`SIMULATION_ONLY`). Renk görünüştür, zemin güvenliği hakkında hiçbir şey söylemez.

## Hipotez (koşudan önce sabitlendi, 2026-12-04 ~19:05; sonra değişmez)

Koşu sayısı: 1. Hesap belirlenimli.

1. **Gerileme yok.** Kameranın gördüğü noktalarda R17'nin doğruluğu ≥ R15'in doğruluğu − 0.5 puan. Bu iki bölgede ayrı ayrı aranır:
   - `tümü`;
   - yakın nesne (≤ 1.5 m; paralaks ve örtüşme burada en sert).
2. **Kapsama.** Yalnız yazılır, eşik yok. Örtme testleri farklı olduğu için kapsama da farklı çıkabilir.

## Ortam

- Experiment ID: EXP_COLOR_004
- Tarih/saat: 2026-12-04 (gece)
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r17-camera-coverage` (koşu anındaki commit, `chain38.log`)
- Komut: `r17_r15_compare.py ~/ika_r18_runs/r17/yard3 ~/ika_r18_runs/r17/r15cmp.json`
- Fiziksel donanım: yok. Simülasyon çekimi.

## Sonuç

### Koşu (2026-12-04 19:03, commit `0ca08a6`) — **geçti**

Kameranın görüntüsüne düşen 36 304 nokta:

| Bölge | R17 kapsama / doğruluk | R15 kapsama / doğruluk |
|---|---|---|
| tümü | %96.6 / **%98.0** | %99.97 / %96.8 |
| ön orta ±20° | %98.3 / **%99.8** | %100 / %97.6 |
| yakın zemin ≤ 4 m | %95.4 / %94.7 | %99.9 / %95.0 |
| yakın nesne ≤ 1.5 m (792 nokta) | %100 / %100 | %100 / %100 |

Ölçütler:
- 1: tuttu.
  - `tümü` bölgesinde R17, R15'ten 1.2 puan yüksek.
  - Yakın nesnede ikisi eşit.
  - Yakın zeminde R17 0.25 puan düşük; pay 0.5.
- 2: yazıldı. R17 noktaların %3.4'ünü boyamadı, çünkü o noktaları "başka bir nesnenin arkasında" saydı. R15'in örtme testi gevşek (4 px hücre, 0.2 m tolerans) ve o noktaları da boyuyor. Ön ortadaki doğruluk farkı (99.8 / 97.6) bu yüzden.

Gözlem (keşif):
- Yakın zemindeki küçük fark büyük olasılıkla örneklemeden geliyor.
  - R17 iki doğrusal örnekleme yapıyor; döşeme kenarında iki rengi karıştırabiliyor.
  - R15 en yakın pikseli alıyor ve saf rengi koruyor.
- Bir sonraki adım olarak renk sınırında en yakın piksel ya da kenar farkında örnekleme denenebilir.
