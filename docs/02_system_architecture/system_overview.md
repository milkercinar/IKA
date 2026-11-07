# System Overview

The canonical architecture is [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md).

2026-11-04 TURAN ürün yönü için [modüler ürün mimarisi](../00_overview/TURAN_PRODUCT_ARCHITECTURE.md) esastır: sabit paletli platform + sabit otonomi/algılama + çıkarılabilir ön görev modülü. Aşağıdaki liste bugünkü ROS/Gateway layer'larını açıklar; modül kimliği, Airy/UM982 ve panorama henüz uygulanmış değildir.

Current layers:

1. Tracked physical base, compute, power and safety.
2. ROS 2 Humble autonomy: sensors, core 3D mapping, 2.5D traversability, coverage survey, localization, Nav2 and safe vehicle control.
3. AI perception: front RGB detection/segmentation and Jetson optimization.
4. Rover Gateway: MQTT + API/WebSocket boundary.
5. Ground Station: map/mission, telemetry, video, detections and logs.
6. Fake/Gazebo implementations with interface parity.

Current logical sensors are one 4D/3D LiDAR, IMU, GNSS/RTK, encoder odometry, one front RGB camera and one requirement-only logical ground-detector head. Mine-aware survey marks suspected hazards and candidate routes; it does not certify cleared land. Future Drone Dock is not current architecture. See the canonical document for constraints.

