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

## Yorum

## Karar
