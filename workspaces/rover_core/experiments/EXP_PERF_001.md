# EXP_PERF_001 — Simülasyon yükü: ekran kartı olmayan ve olan sim kapsayıcısı

## Deney Başlığı

Oğuzhan (2026-12-02): "sistemi çalıştırdığımızda bilgisayarı çok yoruyor". Platform yolu A (Docker'da kal, kapsayıcıya ekran kartı) ile B (Ubuntu 22.04'te doğrudan Humble) arasındaki karardan önce yükün nereden geldiğini ölçmek.

## Hipotez

Koşudan önce sabit (2026-12-02):

- Sayılı ve başsız koşuların yapıldığı `ika-r8` ekran kartsız: Gazebo LiDAR (96 kanal) ve kamerayı EGL üzerinden yazılımla (Mesa) çiziyor. Ana makine yükünün büyük kısmı buradan geliyor.
- Docker'ın kendi yükü küçük; aynı kapsayıcıya ekran kartı verilince (`ika-r8gpu`) işlemci yükü belirgin düşer, gerçek zaman oranı (RTF) artar, test sonuçları değişmez.

## Yöntem

- Aynı imaj (`ika-dev-sim:latest`), aynı kod (`b788e51`), aynı ayarlar; tek fark `--gpus all` + `NVIDIA_DRIVER_CAPABILITIES=all`.
- Sıra, kaymayı dengelemek için dönüşümlü: dağ (r8, gpu, r8, gpu), eşleme (r8, gpu, r8, gpu). Her koşudan önce kapsayıcı yeniden başlatılır. Aynı anda tek Gazebo.
- Ölçümler (2 s'de bir): ana makine işlemci %, bellek, ekran kartı kullanımı ve belleği; 10 s'de bir Gazebo `/stats` gerçek zaman oranı. Test geçti/kaldı ve ana hata ölçüleri.
- Karar ölçütü (eşik değil, yorum): işlemci ortalaması ve RTF farkı; testler iki kapsayıcıda da geçmeli.

## Ortam

- Experiment ID: EXP_PERF_001
- Tarih: 2026-12-02
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Ana makine: Ubuntu 24.04.5, 16 çekirdek, 15 GB RAM, RTX 5060 Laptop 8 GB
- Kapsayıcılar: `ika-r8` (ekran kartsız), `ika-r8gpu` (ekran kartlı)

## Sonuçlar

2026-12-02 11:22–11:50, 8 koşu, hepsi `PASSED`. "Çekirdek-saniye": test sürerken 16 çekirdekte harcanan toplam işlemci zamanı (2 s örnek × kullanım). RAM: test öncesine göre artış. Günlükler `~/ika_r18_runs/perf1`.

| Test | Kapsayıcı | Süre | RTF | İşlemci (ort.) | Çekirdek-saniye | RAM artışı | Ekran kartı |
|---|---|---|---|---|---|---|---|
| eşleme (düz dünya) | ekran kartsız | 162 / 162 s | 0.42 / 0.47 | %58 | 1385 | 1.6 GB | %0 |
| eşleme (düz dünya) | ekran kartlı | 56 / 56 s | 0.96 / 1.00 | %45 | 340 | 1.7 GB | %7–8 |
| dağ (engebeli dünya) | ekran kartsız | 295 / 306 s | 0.55 | %66 | 2146 / 2959 | 3.3 GB | %0 |
| dağ (engebeli dünya) | ekran kartlı | 214 / 216 s | 0.77 / 0.68 | %55 | 1740 / 1779 | 3.4 GB | %4 |

- Ekran kartsız kapsayıcıda LiDAR ve kamera işlemcide yazılımla çiziliyordu (`50_mesa.json`, ekran kartı kullanımı %0).
- Ekran kartıyla düz dünyada aynı test 2.9 kat hızlı ve 4 kat az işlemci işiyle bitti (RTF ~1.0). Engebeli dünyada 1.4 kat hızlı, %20–40 az işlemci işi (RTF 0.7).
- Bellek değişmedi: simülasyonun kendi payı 1.6 (düz) – 3.4 GB (engebeli). Ana makinede test öncesi ~7.7 GB zaten dolu (masaüstü uygulamaları).
- Engebeli dünyada ekran kartıyla da 16 çekirdeğin ~%55'i dolu. Geri kalan yük ROS yığınının kendisi: Gazebo fiziği (büyük çarpışma ağları, ~1 çekirdek), GLIM (~0.3), her biri 0.15–0.25 çekirdek yiyen ~10 Python düğümü (`glim_ground_thinning`, `survey_manager`, `rover_vehicle`, `map_projection`, `lio_map_bridge`, `sim_imu_adapter`, `base_footprint_publisher`, ...). Bu yük Docker'dan çıkınca değişmez.

## Yorum

- Hipotez doğrulandı: asıl yük ekran kartının kullanılmamasıydı; Docker'ın kendi yükü ölçülebilir değil.
- Docker'dan çıkmak (B) işlemci yükünü kendi başına düşürmez; getirisi, tankla (Jetson Orin NX, Ubuntu 22.04, Humble doğrudan) aynı düzende geliştirme ve sadelik.
- Kalan yük için ayrı iş: Python düğümlerinin sıklık ve süre maliyeti (ör. `base_footprint_publisher` 30 Hz'de ~0.14 çekirdek), sim profilinde algılayıcı sıklıkları.

## Karar

- Bütün sim kapsayıcılarına ekran kartı verilir (`--gpus all`, `NVIDIA_DRIVER_CAPABILITIES=all`); sayılı koşular bundan sonra ekran kartlı kapsayıcıda. Eski sayılı sonuçlarla karşılaştırmada RTF farkı not edilir.
- Docker'dan çıkış (B) ve sim/gerçek profilleri Oğuzhan'la planlanır.
