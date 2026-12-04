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

@@R@@
