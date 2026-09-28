# Dataset and Training

## Dataset Kaynakları

Muhtemel kaynaklar:

- Kendi çekilen saha görüntüleri.
- Gazebo sentetik görüntüler.
- Açık datasetler.
- Kayıtlı rover kamera verileri.

## Etiket Türleri

- Bounding box.
- Segmentation mask.
- Terrain class.
- Anomaly label.

## Model Yaklaşımı

- YOLO vb. hazır object detection modelleri değerlendirilebilir.
- Pretrained model ile başlanıp proje dataset'iyle fine-tune yapılabilir.
- Model seçimi Jetson performansıyla birlikte düşünülmelidir.

## Takip Edilecek Bilgiler

- Dataset versiyonu.
- Etiket formatı.
- Eğitim config'i.
- Model versiyonu.
- Test metrikleri.
- Jetson FPS/latency ölçümü.

