# EXP_COLOR_010: Gerçek (yuvarlak) IMX219-200 lensiyle bütün yarım küre

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05 ~14:45, bir IMX219-200 videosu üzerine: "senin bu imx219 200 de görüntü yuvarlak değil mi. Hem bunda nasıl lidar ile aynı noktaları eşleştireceğiz, hem de ground stationdaki pov görüntüsünü nasıl elde edicez."

EXP_COLOR_009'da H2w (2 × IMX219-200) geçti. Ama lens "dikdörtgeni dolduran 160 × 120°, ~10 px/°" olarak modellenmişti. Satıcı değerlerinden (0.87 mm, F2.0, 200°) ve IMX219 sensöründen gerçek lens:

- yuvarlak balıkgözü, daire 200°;
- 1640 × 1232'de f ≈ 388.4 px (~6.8 px/°);
- sensör yüksekliği daireyi yaklaşık 182°'de kesiyor; yanlar ve köşeler siyah.

Bu deney, sipariş adayını gerçeğe yakın lens modeliyle sınar. Yalnız simülasyondur. Eş-uzaklık modeli varsayılmıştır; gerçek lens gelince Kannala-Brandt ya da double-sphere ile kalibre edilmeli. Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz.

## Keşif (eşiksiz, sayılmaz)

Yuvarlak model, pay 0, `step 4`. Veri: `yard3` + EXP_COLOR_008 kayalık/dağ taramaları. Değerler medyan / en kötü:

| Montaj (çift, ±yaw) | Bahçe | Kayalık | Dağ |
|---|---|---|---|
| **±45°, 0° eğim, döndürme yok** | 0.9965 | 0.9962 / 0.9955 | 0.9961 / 0.9923 |
| ±45°, 0°, 90° döndürülmüş | 0.9965 | 0.9931 / 0.9925 | 0.9926 / 0.9906 |
| ±60°, 0°, döndürme yok | 0.9964 | 0.9966 / 0.9960 | 0.9959 / 0.9931 |
| ±90°, 0°, döndürme yok | 0.9936 | 0.9945 / 0.9936 | 0.9945 / 0.9819 |

±45° seçildi: en basit montaj, ve ön tarafta iki kamera örtüşüyor (POV birleştirmesi için).

## Hipotez (koşudan önce sabitlendi, 2026-12-05 ~15:05; sonra değişmez)

**Düzen:** `C2w_imx219_200_circ_2` (`r17_camera_layouts.yaml`).

- 2 × IMX219-200, direk sol/sağ (0.60, ±0.10, 0.50), yaw ±45°, eğim 0, döndürme 0.
- `focal_px 388.4`, `circle_deg 200`, 1640 × 1232.
- `face_px 612`: 90°'lik çizim yüzleri lensin kendi açısal çözünürlüğünde. Önceki deneylerde 1024'tü (~11.4 px/°); bu, yoğunluğu iyimser gösterirdi.

**Veri (hiç kullanılmamış başlangıçlar):**

- rampa başlangıcı `x:=15 y:=0` (önde 10–35°'lik rampalar);
- hendek başlangıcı `x:=137 y:=44`;
- yeni bahçe çekimi `yard10` (bahçe dünyası aramada görüldü; ikincil kanıt).

**Ayarlar:**

- `r17_drive_run.sh`, `--scale 1.0 --rate 2` (yüz boyutu düzenden gelir);
- değerlendirme `--step 2 --margin 0 --every 5 --max-dt 0.3 --edge-abs 0.2 --edge-rel 0.03 --flat-deg 20 --flat-max-edge 3.0`;
- değerlendirmeler Gazebo bittikten sonra tek tek (yüksüz).

**Ölçütler (EXP_COLOR_008/009 ile aynı eşikler):**

1. Kapsama, iki sürüşün her biri: medyan ≥ 0.98, en kötü tarama ≥ 0.96.
2. Kapsama, `yard10`: ≥ 0.98.
3. Yoğun / boyanan: sürüş medyanı ≥ 5×, `yard10` ≥ 5×.
4. Hold-out (sürüşler): medyan ≤ 0.05 m, > 0.2 m payı ≤ %5.
5. Gök sızıntısı (sürüşler, yoğun, medyan): ≤ 0.01.
6. Renk doğruluğu (`yard10`): yoğun ≥ nokta − 2 puan.
7. Süre (sürüşler, medyan, yüksüz): ≤ 1.5 s / tarama.

**Yalnız yazılanlar:** 2–8 m zemin yoğunluğu (nokta/m²), EXP_COLOR_009 H2w ile karşılaştırma.

**Karar kuralı:**

- 1–7 geçerse C2w "gerçek lens değerleriyle simülasyonda doğrulandı" sayılır ve sipariş önerisi olur. Şartları:
  - satıcıda stok;
  - taşıyıcı kartta 2 CSI + 22→15 kablo + IMX219 sürücüsü;
  - gelince lens ve LiDAR–kamera kalibrasyonu.
- Geçmezse sonuç kaydedilir; düzen ya da kamera yeniden aranır.

## Ortam

- Experiment ID: EXP_COLOR_010
- Tarih: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/r17-dense-color` (`IKA-wt-roll`). Ön kayıt commit'i bu dosyanın ilk commit'i.
- Zincir: `~/ika_r18_runs/night/chain57.sh` (chain56 / P8 bittikten sonra). Çıktı: `~/ika_r18_runs/color010/`.
- Fiziksel donanım: yok.

## Sonuç

Koşu: `chain57`, 15:11–15:18. Kayıtlar Gazebo'da tek tek; değerlendirmeler Gazebo bittikten sonra tek tek (yüksüz). Kod `f0fc3ba`; `206da11`'den sonraki commit'ler değerlendirme yolunu değiştirmiyor (POV görünümü, belge).

| | Rampa | Hendek | `yard10` |
|---|---|---|---|
| Kapsama medyan / en kötü | 0.9994 / 0.992 | 0.998 / 0.997 | 0.996 |
| Yoğun / boyanan | **4.6×** | **3.9×** | **4.4×** |
| Hold-out medyan / > 0.2 m | 0.017 m / %2.2 | 0.013 m / %0.1 | 0.004 m / %1.2 |
| Gök (yoğun) | 0.0001 | 0.0001 | — |
| Doğruluk nokta → yoğun | — | — | 0.994 → 0.993 |
| Süre medyan | 0.35 s | 0.52 s | 0.33 s |
| 2–8 m zemin, nokta/m² (boyanan → yoğun) | 59 → 225 | 18 → 73 | — |

**Ölçüt değerlendirmesi:**

- 1, 2, 4, 5, 6, 7 geçti.
- **3 kaldı:** yoğun / boyanan 4.6× ve 3.9× (sürüşler), 4.4× (bahçe), eşik 5×.

**Karar:** C2w (1640 × 1232 modunda) "doğrulandı" sayılmaz.

Yorum (sonucu değiştirmez): gerçek lensle **yarım kürenin tamamı renkleniyor** (kapsama ≥ 0.99). Ama derece başına piksel 6.8; EXP_COLOR_009'daki dolu dikdörtgen modelde ~11.4'tü. Yoğunluk bu yüzden düştü. EXP_COLOR_009 H2w'nin 10–11×'i lens gerçek olmadığı için iyimserdi.

Sonraki adım: aynı kameranın tam çözünürlük modu (3280 × 2464, ~13.6 px/°) EXP_COLOR_011'de tek değişken olarak sınanır.

**Lens duyarlılığı (keşif, eşiksiz):** EXP_COLOR_008 taramaları + `yard3`, `step 4`.

| Odak / daire | Dikey görüş | Bahçe | Kayalık | Dağ |
|---|---|---|---|---|
| 388 px / 200° | 182° | 0.9965 | 0.9962 / 0.9955 | 0.9961 / 0.9923 |
| 402 px (0.9 mm) / 200° | 176° | 0.9964 | 0.9965 / 0.9961 | 0.9964 / 0.9923 |
| 430 px / 190° | 164° | 0.9964 | 0.9965 / 0.9963 | 0.9964 / 0.9929 |
| 460 px / 180° | 153° | 0.9967 | 0.9973 / 0.9972 | 0.9973 / 0.9934 |

Kapsama lensin tam değerine duyarlı değil; değişen derece başına piksel, yani yoğunluk.

Çıktılar: `~/ika_r18_runs/color010/`.
