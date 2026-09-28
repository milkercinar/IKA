# ROS2 Outputs for AI

Status: Draft

## Önerilen Topic Alanları

- `/ai/detections`
- `/ai/terrain`
- `/ai/anomalies`
- `/ai/events`

Kesin isimler interface v1 ile sabitlenmelidir.

## Detection Alanları

Örnek alanlar:

- `stamp`
- `frame_id`
- `class_id`
- `class_name`
- `confidence`
- `bbox`
- `track_id`
- `source`
- `geo_reference`: TBD.

## Event Mantığı

AI her frame'i dış dünyaya göndermek zorunda değildir. Önemli tespitler event olarak özetlenebilir:

- Yeni nesne tespiti.
- Tehlike/anomali.
- Terrain sınıf değişimi.
- Görev açısından önemli durum.

