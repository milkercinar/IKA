# EXP_COLOR_011: IMX219-200 tam çözünürlük modu (yoğunluk)

## Deney Başlığı

EXP_COLOR_010'da gerçek (yuvarlak) IMX219-200 lensiyle yarım küre tamamen renklendi (kapsama ≥ 0.99). Ama 1640 × 1232 modunda (~6.8 px/°) yoğun / boyanan oranı 3.9–4.6× kaldı; eşik 5×.

Bu deney aynı kamera ve montajla sensörün tam çözünürlük modunu sınar:

- 3264 × 2464 @ 21 fps; Jetson `nvarguscamerasrc` mod listesinde var (NVIDIA forum kayıtları, 2026-12-05).
- f = 0.87 mm / 1.12 µm ≈ 776.8 px, ~13.6 px/°.
- Renklendirme 1–2 Hz çalıştığı için 21 fps yeterli.

Kanıtladığı yalnız simülasyondur; lens değerleri satıcıdan (yuvarlak görüntü: Probots açıklaması + Oğuzhan'ın videosu). Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz.

## Hipotez (koşudan önce sabitlendi, 2026-12-05 ~15:30; sonra değişmez)

**Tek değişken:** sensör modu 1640 × 1232 → 3264 × 2464 (`focal_px` 388.4 → 776.8, `face_px` 612 → 1220). Düzen `C2f_imx219_200_circ_full_2`. Montaj, lens dairesi, değerlendirme ayarları EXP_COLOR_010 ile aynı:

- `--step 2 --margin 0 --every 5 --max-dt 0.3 --edge-abs 0.2 --edge-rel 0.03 --flat-deg 20 --flat-max-edge 3.0`;
- kayıt `--scale 1.0 --rate 2`;
- değerlendirmeler Gazebo bittikten sonra tek tek (yüksüz).

**Veri (hiç kullanılmamış başlangıçlar):**

- pürüzlü alan `x:=137 y:=150`;
- alçak çim `x:=137 y:=74`;
- yeni bahçe çekimi `yard11` (ikincil kanıt).

**Ölçütler (EXP_COLOR_008–010 ile aynı eşikler):**

1. Kapsama, iki sürüşün her biri: medyan ≥ 0.98, en kötü tarama ≥ 0.96.
2. Kapsama `yard11` ≥ 0.98.
3. Yoğun / boyanan: sürüş medyanı ≥ 5×, `yard11` ≥ 5×.
4. Hold-out (sürüşler): medyan ≤ 0.05 m, > 0.2 m payı ≤ %5.
5. Gök sızıntısı (sürüşler, yoğun, medyan) ≤ 0.01.
6. Renk doğruluğu (`yard11`): yoğun ≥ nokta − 2 puan.
7. Süre (sürüşler, medyan, yüksüz, bu masaüstü) ≤ 1.5 s / tarama.

**Yalnız yazılanlar:** 2–8 m zemin yoğunluğu (nokta/m²).

**Karar kuralı:**

- 1–7 geçerse 2 × IMX219-200 (tam çözünürlük modu) "gerçek lens değerleriyle simülasyonda doğrulandı" sayılır ve sipariş önerisi olur. Şartları:
  - satıcıda stok;
  - taşıyıcı kartta 2 CSI + 22→15 kablo + IMX219 sürücüsü ve 3264 × 2464 modunun kartta görülmesi;
  - gelince lens ve LiDAR–kamera kalibrasyonu.
- 7 kalırsa (süre), 3 geçiyorsa: yoğunluk için seçenek kaydedilir (Jetson'da ölçülmesi gereken); karar Oğuzhan'a.
- 3 kalırsa: kamera/lens yeniden aranır.

## Ortam

- Experiment ID: EXP_COLOR_011
- Tarih: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/r17-dense-color` (`IKA-wt-roll`). Ön kayıt commit'i bu dosyanın ilk commit'i.
- Zincir: `~/ika_r18_runs/night/chain59.sh` (chain58 / P9 bittikten sonra). Çıktı: `~/ika_r18_runs/color011/`.
- Fiziksel donanım: yok.

## Sonuç

Koşu: `chain59`, 15:33–15:43. Kayıtlar Gazebo'da tek tek; değerlendirmeler Gazebo bittikten sonra tek tek (yüksüz). Kod `d0efe99`.

| | Pürüzlü alan | Alçak çim | `yard11` |
|---|---|---|---|
| Kapsama medyan / en kötü | 0.998 / 0.998 | 0.999 / 0.997 | 0.997 |
| Yoğun / boyanan | 17.6× | 16.8× | 16.1× |
| Hold-out medyan / > 0.2 m | 0.015 m / %2.7 | 0.014 m / %0.9 | 0.003 m / %1.2 |
| Gök (yoğun) | 0.0001 | 0.0 | — |
| Doğruluk nokta → yoğun | — | — | 0.971 → 0.986 |
| Süre medyan (p90) | 0.64 s (0.65) | 0.66 s (0.70) | 0.87 s |
| 2–8 m zemin, nokta/m² (boyanan → yoğun) | 75 → 971 | 56 → 781 | — |

**Ölçüt değerlendirmesi:** 1–7 hepsi geçti.

**Karar (kayıtlı kurala göre):** 2 × IMX219-200, tam çözünürlük modunda, direkte ±45° yaw, "gerçek lens değerleriyle simülasyonda doğrulandı". Sipariş önerisi budur. Şartları:

1. **Stok:** tek bulunan Türk satıcı Robotistan; stok teyit edilemedi. Yurt dışında yaklaşık 23–41 USD/EUR.
2. **Taşıyıcı kart:**
   - 2 CSI girişi;
   - 22→15 pin kablo;
   - JetPack'te IMX219 sürücüsü;
   - 3264 × 2464 modunun `nvarguscamerasrc` listesinde görülmesi.
3. **Gelince:**
   - lens kalibrasyonu (200° için Kannala-Brandt ya da double sphere);
   - LiDAR–kamera dış kalibrasyonu;
   - montaj konumu ≤ 2 cm bilinmeli (EXP_COLOR_005).

**Açık bulgu (ölçütü değiştirmez):** `yard11`'de doğruluk C2w'den düşük.

| Düzen | Nokta | Yoğun |
|---|---|---|
| C2w | 0.994 | 0.993 |
| C2f | 0.971 | 0.986 |

- Aynı çekimde ölçüldü, yani fark çözünürlükten geliyor.
- Nokta boyamada örtüşme lekesini 3 → 6 px yapmak yalnız +0.3 puan verdi (0.974). Yoğun boyama leke kullanmadığı halde o da düştü.
- Neden bulunamadı. Gerçek kamerada kalibrasyondan sonra ölçülmeli.

**Jetson notu:** süreler bu masaüstünde. Orin NX'te tam çözünürlükte iki kamera + yoğun boyama süresi ölçülmedi.

Çıktılar: `~/ika_r18_runs/color011/`.
