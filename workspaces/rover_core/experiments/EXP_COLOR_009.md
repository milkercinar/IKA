# EXP_COLOR_009: Küp yüzü dikişleri olmadan bütün yarım küre (görülmemiş veri)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05: "Yeter ki bütün yarımküre lidarı renklendir. Şimdi bunu yapana kadar dene ve testler yap."

EXP_COLOR_008'de hiçbir düzen tüm ölçütleri geçmedi:

- H2w (2 × IMX219-200) kapsamada kaldı (0.944 / 0.958).
- H4m süre ölçütünü yük altında kayalıkta kaçırdı (1.78 s).

Koşu sonrası tanı, H2w açığının kameradan değil simülasyondan geldiğini gösterdi. Balıkgözü 5 küp yüzüyle çiziliyor ve her yüz kenarından atılan %2 pay, yüzler arasındaki dikişleri kör sayıyor. Gerçek lens tek görüntüdür, dikişi yoktur. Lensin gerçek sınırını zaten `rig.lens_masks` çiziyor.

Kanıtladığı yalnız simülasyondur. Lens açıları satıcı değerlerinden türetildi; gerçek kamera kalibrasyonla doğrulanmalı. Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz.

## Hipotez (koşudan önce sabitlendi, 2026-12-05 ~14:20; sonra değişmez)

**Tek değişken:** görüntü kenar payı 0.02 → **0**, hem nokta boyamada hem kapsama ölçüsünde (`r17_dense_eval.py --margin 0`). Yoğun boyama zaten 0 kullanıyordu. Geri kalan her şey EXP_COLOR_008 ile aynı:

- düzen dosyası;
- `--step 2 --every 5 --max-dt 0.3`;
- `--edge-abs 0.2 --edge-rel 0.03 --flat-deg 20 --flat-max-edge 3.0`;
- sürüş deseni ve gerçek görüntü boyutu (`--scale 1.0 --face-px 1024 --rate 2`).

**Düzenler:**

- **H2w_imx219_200_2:** 2 × IMX219-200, 2 CSI.
- **H4m_imx219_160_2_usb_2:** 2 × IMX219-160 + 2 × IMX179 USB.

- **H2m_imx219_170_2:** 2 × IMX219-170, ±40° yaw, 0° eğim, 90° döndürülmüş, 2 CSI.
  - Neden: IMX219-200'ün tek Türk satıcısında (Robotistan) stok teyit edilemedi; 170° aynı mağazada listeli.
  - Ön kayda koşudan önce eklendi (14:40, hiçbir EXP_COLOR_009 kaydı alınmamışken).
  - Seçim keşfi (gerçek lens modeli, pay 0, EXP_COLOR_008 sürüş taramaları + `yard3`, sayılmaz), kayalık medyan / en kötü, dağ medyan / en kötü, bahçe:

| Düzen | Kayalık | Dağ | `yard3` |
|---|---|---|---|
| 2 × 200, ±45 0° (H2w) | 0.994 / 0.994 | 0.993 / 0.982 | 0.994 |
| 2 × 170, ±40 0° (H2m) | 0.992 / 0.991 | 0.990 / 0.980 | 0.986 |
| 2 × 170, ±40 −5° | 0.995 / 0.994 | 0.994 / 0.980 | 0.979 |
| 2 × 170, ±45 0° | 0.986 / 0.985 | 0.984 / 0.974 | — |
| 2 × 170, ±50 + 1 IMX179 yukarı | 0.982 / 0.980 | 0.979 / 0.978 | — |

  Pozitif eğim kapsamayı düşürüyor: kaçan noktalar yakın zeminde.

H2n alınmadı: pay 0 keşfinde de lens açısı yetmedi (dağ en kötü 0.866).

**Veri (hiç kullanılmamış başlangıçlar, `rough_terrain.sdf` `starts`):**

- merdiven başlangıcı `x:=15 y:=-35`: önde basamaklar ve yan duvar;
- uzun çim başlangıcı `x:=137 y:=104`: yalnız görsel çim, LiDAR görür;
- yeni bahçe çekimi `yard9` (bahçe dünyası aramada görüldü; ikincil kanıt).

**Süre ölçümü:** bütün değerlendirmeler Gazebo zinciri bittikten sonra **tek tek** koşar (paralel yok, Gazebo yok). EXP_COLOR_008'deki yük karışıklığı böyle giderilir.

**Ölçütler:** her düzende ayrı, EXP_COLOR_008 ile aynı eşikler.

1. **Kapsama (ağ), iki sürüşün her biri:** tarama medyanı ≥ 0.98, en kötü tarama ≥ 0.96.
2. **Kapsama (ağ), `yard9`:** ≥ 0.98.
3. **Yoğun / boyanan:** sürüş medyanı ≥ 5×, `yard9` ≥ 5×.
4. **Hold-out (sürüşler):** medyan ≤ 0.05 m, > 0.2 m payı ≤ %5.
5. **Gök sızıntısı (sürüşler, yoğun, medyan):** ≤ 0.01.
6. **Renk doğruluğu (`yard9`):** yoğun ≥ nokta − 2 puan. Pay 0'ın kenar piksellerinde renk hatası getirmediğini bu ölçüt sınar.
7. **Süre (sürüşler, medyan, yüksüz):** ≤ 1.5 s / tarama.

**Karar kuralı:**

- 1–7 hepsini geçen düzen "simülasyonda doğrulandı" sayılır.
- Sipariş önerisi geçenlerin en ucuzudur (H2m < H2w < H4m).
- Önerinin şartları:
  - satıcıda stok;
  - taşıyıcı kartta 2 CSI girişi + 22→15 kablo + IMX219 sürücüsü teyidi;
  - gelince gerçek kalibrasyon.
- Hiçbiri geçmezse sonuç kaydedilir ve düzen yeniden aranır.

## Ortam

- Experiment ID: EXP_COLOR_009
- Tarih: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/r17-dense-color` (`IKA-wt-roll`). Ön kayıt commit'i bu dosyanın ilk commit'i.
- Zincir: `~/ika_r18_runs/night/chain55.sh` (chain54 bittikten sonra). Çıktı: `~/ika_r18_runs/color009/`.
- Fiziksel donanım: yok.

## Sonuç

Koşu: `chain55`, 14:24–14:55. Kayıtlar Gazebo'da tek tek alındı. Değerlendirmeler Gazebo bittikten sonra tek tek koştu (yüksüz). Kod `96cfa19`; değerlendirme kodu `2ef1b70` ile aynı, aradaki commit'ler yalnız belge.

**Sürüşler:**

| Düzen / sürüş | Kapsama medyan / en kötü | Yoğun / boyanan | Hold-out medyan / > 0.2 m | Gök | Süre |
|---|---|---|---|---|---|
| H2m merdiven | 0.994 / **0.957** | 10.5× | 0.016 m / %2.2 | 0.0001 | 0.54 s |
| H2m uzun çim | 0.989 / **0.959** | 9.7× | 0.014 m / %3.1 | 0.0001 | 0.56 s |
| H2w merdiven | 0.997 / 0.995 | 10.9× | 0.015 m / %2.1 | 0.0001 | 0.54 s |
| H2w uzun çim | 0.997 / 0.971 | 10.1× | 0.014 m / %3.0 | 0.0001 | 0.56 s |
| H4m merdiven | 1.000 / 0.982 | 17.1× | 0.016 m / %2.3 | 0.0001 | 1.00 s |
| H4m uzun çim | 0.998 / 0.984 | 16.9× | 0.014 m / %3.2 | 0.0001 | 1.06 s |

**`yard9`:**

| Düzen | Kapsama | Yoğun / boyanan | Doğruluk nokta → yoğun |
|---|---|---|---|
| H2m | 0.986 | 9.7× | 0.993 → 0.996 |
| H2w | 0.994 | 7.8× | 0.993 → 0.995 |
| H4m | 0.994 | 20.3× | 0.993 → 0.996 |

**Ölçüt değerlendirmesi:**

- **H2w:** 1–7 geçti.
- **H4m:** 1–7 geçti. Yüksüz süre 1.00–1.06 s; EXP_COLOR_008'deki 1.78 s yükten geliyordu.
- **H2m:** 1 kaldı (en kötü tarama 0.957 / 0.959 < 0.96). Diğerleri geçti.

Kayıtlı kurala göre H2w ve H4m "simülasyonda doğrulandı"; en ucuz geçen H2w.

**Ancak sonuç sipariş için kullanılmaz (koşudan sonra, 14:45, Oğuzhan'ın gözlemi).** Oğuzhan bir IMX219-200 videosunda görüntünün **yuvarlak** olduğunu gösterdi. Satıcı değerleri (0.87 mm odak, 200°) ve IMX219 sensörü (3.68 × 2.76 mm) bunu doğruluyor:

- görüntü dairesi yaklaşık 3.04 mm;
- sağ ve sol siyah, üst ve alt hafif kesik;
- yatay 200°, dikey yaklaşık 182°;
- 1640 × 1232 modunda f ≈ 388 px, yani ~6.8 px/°.

Bu deneyde H2w lensi "dikdörtgeni dolduran 160 × 120°" olarak modellenmişti (~10 px/°). Yani H2w'nin geçtiği model gerçek lens değil. Bu ölçütleri değiştirmez, ama sipariş önerisi EXP_COLOR_010'a (yuvarlak model) kalır.

IMX219-160/170 için satıcının odak değerleri (3.15 mm / 2.2 mm) köşegen açılarıyla tutarsız; gerçek biçimleri kalibrasyonla ya da örnek görüntüyle belirlenmeli.

Çıktılar: `~/ika_r18_runs/color009/`.
