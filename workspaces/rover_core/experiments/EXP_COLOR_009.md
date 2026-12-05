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
- Sipariş önerisi geçenlerin en ucuzudur (H2w < H4m).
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

(koşudan sonra)
