# Ground Station örnek paketi `ground_station_v0.1` — SİMÜLASYON VERİSİ

**Kimin için:** Zeynep (TURAN Ground). Oğuzhan için de Gateway (R11) ve renkli bulut entegrasyonu (R15) referansı.
**Ne için:** Yer istasyonunda tespitleri ve renkli 3B bulutu göstermeyi Gazebo açmadan, gerçek çıktımızla geliştirebilmek (`deadlines.pdf` AI W07: "renkli 3B bulut çıktısını GCS ile ortak örnek üzerinden göster").

> ⚠️ Bu paketteki her şey **simülasyondur** (Gazebo kanonik dünya + test için eklenen insan, sırt çantası ve kırmızı kutu). Gerçek sensör verisi değildir. Ekranda "simulated" etiketiyle gösterilmeli.

| Dosya | İçerik |
| --- | --- |
| `detections.jsonl` | Her satır bir MQTT `perception/detections` mesajı; `interfaces/schemas/perception_detections.schema.json` **1.0.0**'a birebir uygun (131 mesaj) |
| `detections_index.csv` | `message_id` → ROS simülasyon zaman damgası (ns), mesajdaki tespit sayısı |
| `colorized_scan.ply` | Tek bir `/perception/lidar/colorized_points` taraması (29 888 nokta) |
| `colorized_map.ply` | 117 taramanın `map` çerçevesinde birleştirilmiş hali; 10 cm'lik hücre başına bir nokta (116 946 nokta) |
| `manifest.json` | Sürümler, sayılar, frame/birim, her dosyanın sha256'sı, `"simulated": true` |
| `preview_map.jpg` | `colorized_map.ply`'nin önizlemesi |

## Tespit mesajları (`detections.jsonl`)

Örnek satır (kısaltılmış):

```json
{"schema_version":"1.0.0","message_id":"d4bcd948-…","rover_id":"ika-dev-ilker","timestamp":"2026-11-25T11:13:57.370Z",
 "data":{"source":{"sensor":"camera_front","frame_id":"camera_front_optical_frame",
                   "model_version":"rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2","dataset_version":"dataset_v0.2+dataset_v0.1"},
         "image":{"width_px":1280,"height_px":720},
         "detections":[{"class_id":"person","confidence":0.9479,"bbox_px":{"center_x":537.48,"center_y":333.9,"width":68.82,"height":244.79}}, …]}}
```

- **Sınıflar:** `person`, `car`, `truck`, `backpack`. `backpack` zararsız **işaret nesnesidir**; ekranda "mayın" ya da "tehlike" yazılmamalı.
- **`confidence`:** 0.40 ve üstü yayınlanır (model kartındaki eşik).
- **`bbox_px`:** 1280×720 kamera görüntüsünde piksel cinsinden kutu merkezi, genişliği ve yüksekliği.
- **Boş liste geçerlidir:** 131 mesajın 72'sinde tespit var. Rover dönerken nesneler kameradan çıkıyor ve mesaj boş geliyor; ekran bunu "şu an tespit yok" olarak göstermeli.
- **`timestamp`:** kayıt anındaki gerçek UTC saati. Simülasyon saati, simülatörün başlangıcından beri geçen saniyedir; o değer `detections_index.csv`'de.
- **Gerçek bir yanlış alarm var:** Mesajlardan birinde sahnede olmayan bir `truck` (0.51) var; rover dönerken model kutuyu ya da duvarı kamyon sanmış. Bilerek bırakıldı: ekranın tek karelik yanlış alarmlarla nasıl başa çıkacağını (ör. birkaç kare doğrulama) denemek için gerçekçi bir örnek.

## Renkli bulut (`*.ply`)

- **Biçim:** PLY, `binary_little_endian`. Her nokta: `x y z` (float32, metre) ve `red green blue` (0–255). three.js `PLYLoader`, CloudCompare ve MeshLab doğrudan açar.
- **Koordinat:** `map` çerçevesi, REP-103: x başlangıçta ileri, y sola, z yukarı. Rover başlangıçta orijinde duruyordu.
- **İçerik:** Yalnız ön kameranın gördüğü, renklendirilebilen LiDAR noktaları (2026-11-07 kararı). Tam geometri ayrı bir topic'te (`/mapping/points`).
- **ROS karşılığı:** `/perception/lidar/colorized_points` (`sensor_msgs/PointCloud2`, alanlar `x,y,z,rgb`; `rgb` float32 içinde paketli `0x00RRGGBB`). PLY bu verinin dosyaya yazılmış halidir.
- **Aktarım:** Ham nokta bulutu MQTT ile gitmez. 3B aktarım protokolü (API/artifact, parça/sürüm/checksum) **henüz belirlenmedi (TBD)**. Bu dosyalar yalnız ortak örnek; aktarım biçimi değildir.

## Nasıl üretildi, nasıl doğrulanır?

```bash
bash ai/tools/record_ground_station_sample.sh                               # headless Gazebo + nodlar + 25 s kayıt
python3 ai/tools/validate_ground_station_sample.py ai/samples/ground_station_v0.1   # şema + sha256 + PLY kontrolü
```

## Senden (Zeynep) beklenen geri bildirim

1. Bu PLY düzeni senin 3B görüntüleyicine uygun mu? Farklı bir biçim (ör. PCD, renk ayrı alan, seyreltme) gerekirse söyle.
2. Tespit mesajlarında eksik bulduğun bir bilgi var mı? Örneğin nesnenin mesafesi/konumu (`EXP_FUSION_002` ile ~0.15 m doğrulukla hesaplanabiliyor). Ekleme şema değişikliği ve ADR gerektirir.
