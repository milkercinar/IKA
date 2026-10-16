# Jetson Optimization

## Hedef

AI inference'ın seçilecek Jetson-family edge computer üzerinde gerçek zamanlı veya görev için yeterli hızda çalışması. Kesin Jetson modeli, JetPack/CUDA/TensorRT uyumluluğu, güç bütçesi, tedarik ve mekanik boyutlar birlikte incelenmeden dondurulmaz; 2026-10-07 itibarıyla fiziksel kart yoktur ve model TBD'dir.

## Değerlendirilecek Adımlar

- Model boyutu seçimi.
- ONNX export.
- TensorRT optimizasyonu.
- Input çözünürlüğü ayarı.
- Batch size.
- FP16/INT8 değerlendirmesi.
- Kamera pipeline optimizasyonu.

## Ölçülecekler

- FPS.
- Latency.
- GPU/CPU kullanımı.
- Bellek kullanımı.
- Sıcaklık.
- Güç tüketimi.

Kesin performans hedefi TBD.

## Donanım Seçim Kapısı

- AI ekibi aday modelin ölçüm hedeflerini ve minimum compute ihtiyacını çıkarır.
- Oğuzhan ROS2/driver ve rover entegrasyonunu; Nisa Koyak güç/elektrik güvenliği ve electrical interfaces'i; Ahmet Bağcı mekanik zarf, soğutma ve montajı inceler.
- Kabul edilen tam parça numarası `config/hardware/bom.yaml` ve hardware-to-CAD handoff içine girmeden `Dockerfile.jetson` taban imajı kesinleştirilmez.
- Laptop için `Dockerfile.ai`, Jetson deployment ortamı değildir; ARM64 JetPack/TensorRT imajı kart ve board image kesinleştikten sonra ayrı ele alınır.
