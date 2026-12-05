# EXP_COLOR_008: Bütçe kameralarıyla bütün LiDAR yarım küresi (yoğun renk)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05:

- "tanesi maximum 5 bin TL ... türkiyeden alabileceğim ... setupıma bağlayabileceğim"
- "önce sen bu sistemi bir dene. Bu kameraların özellikleri ile renklendirmeyi dene. Başarabilirsen sipariş edicem. Bu arada isteğe bağlı kamera sayılarını ve açılarını değiştirebilirsin. Yeter ki bütün yarımküre lidarı renklendir."

EXP_COLOR_007'de yöntem doğrulandı (T3 geçti). Ama 2–3 kamera, yanlara ya da ileriye bakınca, yarım kürenin yalnız %37–82'sini gördü.

Kanıtladığı yalnız simülasyondur. Lens açıları satıcıların köşegen değerinden türetildi (eş-uzaklık modeli). Gerçek kamera kalibrasyonla doğrulanmalı. Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz.

## Keşif (eşiksiz, düzeni şekillendirdi; ölçüt sayılmaz)

**Kapsama ölçüsü** (`dense.coverage_mesh`): bir LiDAR noktası, şu üç koşulu sağlarsa sayılır:

- bir kamera onu görüntüler (kenar payı %2);
- nokta gövde maskesinde değildir;
- tarama ağı o pikselde noktadan yakın değildir (tolerans 0.10 m + %3 menzil).

İlk arama, nokta "lekeli" derinlik tamponuyla yapıldı. Bu, yatık zeminde 3–8 m'deki noktaları yanlışlıkla gizli sayıyordu: 4 kamerayla %96.5 yerine leke olmadan %99.9. O yüzden ağ ölçüsüne geçildi.

**Arama** (`r17_symmetric_search.py`):

- Veri: geliştirme verisi `yard3` + `drive2_A` (5 tarama).
- Ayna çiftleri direkte LiDAR'ın sol ve sağında; tekil kameralar ortada.

| Seçenek | Bahçe | Sürüş |
|---|---|---|
| 2 × IMX219-160 | %92.8 | %97.2 |
| 2 × IMX219-160 + 2 × IMX179 USB | %99.5 | %99.8 |
| **2 × IMX219-200, ±45° yaw, 90° döndürülmüş** | **%99.2** | **%99.0** |
| 3 × IMX219-200 (3 CSI gerekir) | %99.9 | %99.9 |

## Hipotez (koşudan önce sabitlendi, 2026-12-05 ~14:00; sonra değişmez)

Düzenler (`r17_camera_layouts.yaml`):

| Düzen | Kameralar | Bağlantı | Fiyat (TL, satıcı sayfası) |
|---|---|---|---|
| **H2w_imx219_200_2** | 2 × IMX219-200 | 2 CSI | 2 × ~1.950 (Robotistan) |
| **H4m_imx219_160_2_usb_2** | 2 × IMX219-160 + 2 × IMX179 USB | 2 CSI + 2 USB | 2 × 1.631 (SAMM) + 2 × 3.540 (Direnc.net) |
| **H2n_imx219_160_2** | 2 × IMX219-160 | 2 CSI | 2 × 1.631 (referans, en ucuz) |

**Veri (değerlendirme bir kez, belirlenimli):**

- **Görülmemiş arazi** (`rough_terrain.sdf`, aramada hiç kullanılmadı): her düzen için iki sürüş, aynı sürüş deseni (`r17_drive_cmd.py`), gerçek görüntü boyutu (`--scale 1.0 --face-px 1024 --rate 2`):
  - kayalık başlangıcı (`x:=-40 y:=40`);
  - dağ başlangıcı (`x:=-52 y:=-40`).
- **Bahçe `yard8`:** yeni çekim. Aynı bahçe dünyası aramada `yard3` olarak görüldü; bu yüzden ikincil kanıt.

**Ayarlar:**

- `--step 2 --every 5 --max-dt 0.3`;
- `--edge-abs 0.2 --edge-rel 0.03 --flat-deg 20 --flat-max-edge 3.0`.

**Ölçütler, her düzende ayrı:**

1. **Kapsama (ağ), görülmemiş sürüşler:**
   - iki sürüşün her birinde tarama medyanı ≥ 0.98;
   - en kötü tarama ≥ 0.96.
2. **Kapsama (ağ), `yard8`:** ≥ 0.98.
3. **Yoğunluk:**
   - sürüşlerde yoğun nokta / boyanan nokta medyanı ≥ 5×;
   - `yard8`'de yoğun / boyanan ≥ 5×.
4. **Geometri (hold-out, sürüşler):** medyan ≤ 0.05 m, > 0.2 m payı ≤ %5.
5. **Gök sızıntısı (sürüşler, medyan):** ≤ 0.01.
6. **Renk doğruluğu (`yard8`):** yoğun ≥ nokta boyama − 2 puan.
7. **Süre (sürüşler, bu masaüstü, medyan):** ≤ 1.5 s / tarama.

**Yalnız yazılanlar, eşik yok:**

- 2–8 m zemin yoğunluğu (dağda düz zemin varsayımı geçersiz);
- yukarıdan haritalar;
- kamera başına gövde maskesi.

**Karar kuralı:**

- 1–7 hepsi geçen düzenler "simülasyonda doğrulandı" sayılır.
- Sipariş önerisi geçenlerin en ucuzudur. Sıra: H2n < H2w < H4m.
- Önerinin şartları:
  - satıcıda stok teyidi;
  - taşıyıcı kartın 2 CSI girişi ve IMX219 sürücüsü teyidi;
  - gelince gerçek kalibrasyon.
- Hiçbiri geçmezse sonuç kaydedilir; kamera sayısı ya da açıları yeniden aranır.

## Ortam

- Experiment ID: EXP_COLOR_008
- Tarih: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/r17-dense-color` (`IKA-wt-roll`). Ön kayıt commit'i bu dosyanın ilk commit'i.
- Komutlar:
  - `R17_LAUNCH_ARGS="world:=<rough_terrain.sdf> x:=.. y:=.." R17_RIG_ARGS="--scale 1.0 --face-px 1024 --rate 2" r17_drive_run.sh OUT LAYOUT`;
  - `r17_run_yard.sh yard8`;
  - `r17_dense_eval.py drive|yard ... --step 2`.
- Fiziksel donanım: yok.

## Sonuç

Koşular: `chain53` (13:40–13:55, Gazebo'da tek tek), değerlendirme `r17_dense_eval.py --step 2` (pay 0.02, kayıtlı ayar).

**Sürüşler (görülmemiş arazi):**

| Düzen / sürüş | Kapsama medyan / en kötü | Yoğun / boyanan | Hold-out medyan / > 0.2 m | Gök (yoğun) | Süre medyan |
|---|---|---|---|---|---|
| H2w kayalık | 0.944 / 0.912 | 11.7× | 0.015 m / %2.3 | 0.0001 | 0.82 s |
| H2w dağ | 0.958 / 0.928 | 12.4× | 0.015 m / %2.0 | 0.0001 | 0.84 s |
| H4m kayalık | 0.996 / 0.994 | 17.0× | 0.016 m / %2.4 | 0.0002 | **1.78 s** |
| H4m dağ | 0.993 / 0.985 | 18.5× | 0.016 m / %2.2 | 0.0001 | 1.45 s |
| H2n kayalık | 0.886 / 0.870 | 10.0× | 0.016 m / %2.5 | 0.0001 | 0.76 s |
| H2n dağ | 0.907 / 0.784 | 10.5× | 0.015 m / %2.0 | 0.0001 | 0.86 s |

**`yard8`:**

| Düzen | Kapsama | Yoğun / boyanan | Doğruluk nokta → yoğun | Süre |
|---|---|---|---|---|
| H2w | 0.9938 | 7.8× | 0.993 → 0.995 | 0.43 s |
| H4m | 0.9943 | 20.3× | 0.993 → 0.996 | 0.94 s |
| H2n | 0.930 | 10.2× | 0.988 → 0.990 | 0.56 s |

**Ölçüt değerlendirmesi:**

- **H2w:** 1 kaldı (0.944 / 0.958 < 0.98; en kötü 0.912 / 0.928 < 0.96). 2–7 geçti.
- **H4m:** 1–6 geçti. 7 kayalıkta kaldı (1.78 s > 1.5 s), dağda geçti (1.45 s).
  - Not (sapma değil, bağlam): altı değerlendirme üçlü paralel koştu ve aynı anda Gazebo'da P6 gap koşusu vardı. Süre bu yükle ölçüldü. Kayıtlı sonuç yine "kaldı"dır.
- **H2n:** 1 ve 2 kaldı.

**Karar (kayıtlı kurala göre):** hiçbir düzen 1–7'nin hepsini geçmedi. "Simülasyonda doğrulandı" denmez. Sipariş önerisi bu deneyden çıkmaz.

## Koşu sonrası tanı (eşiksiz; sonuçları değiştirmez)

H2w'nin kaçırdığı noktalar araştırıldı (kayalık sürüşü, 3 tarama):

- Gerçek lens modeliyle (tek görüntü, dikişsiz) aynı taramalarda kapsama **0.993–0.994**.
- Simülasyonda bir balıkgözü 5 küp yüzüyle (her biri 90°) çiziliyor. Kapsama ölçüsü her yüzün kenarından %2 pay atıyor. Bu, yüzler arası **dikişlerde** 2 × %2 × 90° ≈ 3.6°'lik şeritleri kör sayıyor. Gerçek lenste dikiş yok.
- İki H2w kamerası yaw ±45'te; ön yüzlerinin dikişi ikisinde de tam ön eksende (yaw 0). Bu yüzden orayı başka kamera da kapatamıyor.
- Aynı taramalar, yalnız pay değişince:

| Pay | 22.3 s | 34.9 s | 47.4 s |
|---|---|---|---|
| 0.02 (kayıtlı) | 0.945 | 0.962 | 0.920 |
| 0.005 | 0.988 | 0.991 | 0.970 |
| 0 | 0.996 | 0.996 | 0.996 |

- Yoğun boyama (`dense.dense_points_grid`) zaten pay 0 kullanıyor. Ölçü, boyamanın kendisinden daha katıydı. Nokta boyama (`colorize`) ise 0.02 kullanıyor; canlı görüntüde de dikiş şeritleri boyanmıyordu.
- Pay 0, bu deneyin kendi sürüş verisinde (keşif olarak, sayılmaz), medyan / en kötü:
  - H2w: kayalık 0.996 / 0.995, dağ 0.995 / 0.993;
  - H4m: 0.999 / 0.999, 0.998 / 0.996;
  - H2n: 0.972 / 0.971, 0.967 / 0.866 (lens açısı gerçekten yetmiyor).

Bu tanı ölçütü geriye dönük değiştirmez. Düzeltme yeni, görülmemiş veriyle EXP_COLOR_009'da sınanır.

Çıktılar: `~/ika_r18_runs/color008/` (`eval_yard8.json`, `eval_drive_*.json`, sürüş kayıtları).
