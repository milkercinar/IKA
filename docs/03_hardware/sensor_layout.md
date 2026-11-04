# Sensor Layout

2026-11-04 TURAN ürün yerleşimi için [tek kaynak sensör/GNSS tasarımı](TURAN_SENSOR_AND_GNSS_DESIGN.md) geçerlidir. Aşağıdaki maddeler **mevcut contract minimumu** ve generic sim baseline'ıdır; Airy 96 öne yatay aday yerleşimi, çift onboard UM982 anteni ve çoklu RGB panorama ürün hedefi olarak ayrıca değerlendirilir. Ürün yönü tek başına ek frame/topic açmaz.

Status: Current boundary fixed; physical dimensions/transforms TBD.

## Current Sensors

- One 4D/3D point-cloud LiDAR.
- Minimum one front RGB camera; additional camera count/roles/frames TBD.
- IMU.
- Canonical GNSS/RTK solution plus two required onboard antenna-mast mounting positions; receiver/heading topology TBD.
- Wheel/track encoders.
- One logical front ground-detector head for the v1 simulation/contract; exact physical count and model TBD.

LiDAR should preserve useful field of view. The minimum front camera supports perception and core minimum colorized point cloud; additional cameras are hardware/compute/FOV evidence-gated. GNSS antenna masts avoid obstruction/interference; IMU alignment/vibration isolation and encoder integrity must be measured. The ground-detector mount must support validated head-to-ground geometry, cable protection and swept-path coverage. One accessible head is evaluated first; multiple heads require evidence and ADR.

Çoklu RGB/panorama artık ürün hedefidir; kesin kamera sayısı/lensleri/360 kapsama ve ROS frame/topic'leri frozen değildir. A multi-position physical mast does not create ROS frames/topics by itself. Exact mounts and transforms require selected model datasheets, Ahmet Bağcı liderliğindeki canonical CAD, as-built hardware measurements and calibration; do not guess.

## Mast and External Interface Layout

- `lidar_link` and minimum `camera_front_link` share a rigid LiDAR-camera calibration mast with measurable common datums, non-occluding brackets and protected data/power routes.
- Two GNSS antenna masts provide open-sky, repeatable onboard mount points. Their baseline/orientation are measured relative to `base_link`; no dual-heading claim without exact receiver support.
- Field communication uses a separate mast/feed-through and internal radio/modem envelope, with RF separation and no sensor occlusion.
- Detector remains front/forward-diagonal with measured height and swept footprint.
- External service panel location is coordinated so key switch, E-stop and charge access do not interfere with sensor views, antennas, tracks or service removal.
