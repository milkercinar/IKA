# EXP_COLOR_012: IMX219-200 renklendirmesini netleştirme (düzeltilmiş bahçe çekimi + canlı simde ölçüm)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05 gece: "lidar renklendirmeyi de netleştirip bitir ama bunu için internetten gerçek kameraları ve görüntülerini araştırarak yap".

**Gerçek kamera kontrolü (2026-12-05 gece, `docs/15_research/r17_real_cameras.yaml` `night_check_2026_12_05`):**

- **Örnek görüntü:** satıcıların yayımladığı IMX219-200 örnek çekimi bulunamadı. Seeed veri sayfası ve Waveshare belgelerinde yalnız ürün fotoğrafı var.
- **Yuvarlak görüntü:** üç bağımsız kaynak uyuşuyor:
  - Oğuzhan'ın videosu;
  - Probots ("siyah köşeli daire");
  - 0.87 mm odak uzaklığı ile 3.68 × 2.76 mm sensör hesabı.
- **İzdüşüm modeli açık:** eşit uzaklık mı, eşit katı açı mı? Bu, kamera gelince kalibrasyonla kesinleşir.
- **Stok:** Robotistan'da stokta, 1.948,54 TL (sayfa doğrudan okundu, ~22:00).
- **Jetson Orin NX:** Waveshare belgesine göre destekli; `jetson-io` içinde "Camera IMX219 Dual".
- **Kablo:** düz CSI kablosu ~25 cm için tasarlanmış. Robotistan'da 500 mm 15→22 kablo var (Orin taşıyıcısına uyumu doğrulanmadı). Arducam ağ kablolu uzatma kiti 10 m'ye kadar.

**EXP_COLOR_011 değerlendirme hatası (2026-12-05 gece bulundu):**

- `r17_color_yard.py` render'ları ad + poz ile tekilleştiriyordu, çözünürlüğe bakmıyordu. C2f (C2w pozu, 1220 px) bu yüzden hiç kendi render'ını almadı.
- Değerlendiriciler önceki bir düzenin öneksiz `cam_left`/`cam_right` yüzlerine düştü:
  - başka yaw/eğim;
  - y 0.07, oysa C2f'de 0.10;
  - 1024 px.
- Bu nedenle `yard11` C2f doğruluğu (0.971 / 0.986) yanlış görüntülerle ölçüldü. Aynı hata `yard8`'deki H2n'yi de etkiledi (EXP_COLOR_008).
- Düzeltme `5c2b49e`:
  - çekim her düzeni kendi boyutunda render eder;
  - `r17_evaluate.layout_renders` başka pozdaki render'ı reddeder.
- Sürüş değerlendirmeleri (`rig.yaml` ile) etkilenmedi.

Yalnız simülasyon. Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz.

## Hipotez A — düzeltilmiş bahçe çekimi (koşudan önce sabitlendi, 2026-12-05 ~21:10; sonra değişmez)

Yeni çekim `yard12`, düzeltilmiş üreticiyle (`f705df2`). C2f ve C2w aynı çekimde değerlendirilir. Ayarlar EXP_COLOR_011 ile aynı: `--step 2 --margin 0 --edge-abs 0.2 --edge-rel 0.03 --flat-deg 20 --flat-max-edge 3.0`.

Kayıt: önceki düşüş değerlendirme hatasıydı; çözünürlük doğruluğu düşürmez.

| # | Ölçüt (C2f) | Eşik |
|---|---|---|
| A1 | Kapsama | ≥ 0.98 |
| A2 | Doğruluk, nokta | ≥ 0.98 **ve** ≥ C2w − 0.01 |
| A3 | Doğruluk, yoğun | ≥ nokta − 0.02 |
| A4 | Yoğun / boyanan | ≥ 5× |

**Karar:**

- A1–A4 geçerse EXP_COLOR_011'deki "açık bulgu" kapanır.
- Biri düşerse bulgu açık kalır ve nedeni yeniden aranır.

## Bölüm B — canlı renklendirme

Canlı ölçüm tam simde yapılacak: Gazebo + LiDAR + 2 × IMX219-200 + `r17_live_colorize.py`, sürüş deseniyle; ölçüm `r17_live_probe.py` ile.

Önce bir pilot koşulur (sayılmaz). Eşikler pilottan sonra, sayılan koşudan önce bu dosyaya eklenir.

## Ortam

- Experiment ID: EXP_COLOR_012
- Tarih: 2026-12-05/06
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/r17-live-c2` (`IKA-wt-roll`). Zincir `~/ika_r18_runs/night/chain68.sh`, çıktı `~/ika_r18_runs/color012/`.
- Fiziksel donanım: yok.

## Sonuç

(koşudan sonra)
