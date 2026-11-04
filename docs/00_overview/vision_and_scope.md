# Vision and Scope

Güncel ürün kimliği ve üç sistemli modüler yön için [TURAN Product Architecture](TURAN_PRODUCT_ARCHITECTURE.md) esastır. TURAN Robotics ekip/marka, TURAN İKA ürün, `IKA` repository adıdır. Okul yazılım gösterimi simülasyonda doğrulanır; fiziksel platform ayrı kabul kapısındadır.

## Current Senior Design Scope

Autonomous tracked rover for hazardous/difficult-area exploration, core 3D mapping, mine-aware bounded-area survey and AI-assisted situational awareness.

Core: physical rover, ROS 2/Gazebo development, 3D SLAM/localization/navigation, 2.5D traversability, coverage planning, GNSS/RTK+IMU+encoder fusion, obstacle avoidance, normalized ground-detector indication/anomaly mapping, front-camera detection/segmentation, Ground Station, remote monitoring/mission assignment and systematic experiments.

Physical rover is primary. A contract-identical simulation demonstration is the procurement/sponsorship contingency.

Current execution mode is simulation-primary physical pre-integration. A partial tracked/drive/battery/compute/RC platform is reported present but unverified; major sensors/detector/network remain absent. It must not be described as fully selected, accepted or autonomous-ready.

## Current Sensor Scope

Mevcut ROS sözleşmesinde one 4D/3D LiDAR, one front RGB camera, IMU, GNSS/RTK, encoder odometry and one logical ground-detector head bulunur. Yeni ürün hedefi çoklu RGB kamerayla operatör panorama ve daha geniş 3B renk kapsamasıdır; fiziksel sayı/lens ve yeni ROS frame/topic henüz frozen değildir. Airy 96 ve UM982 yalnız adaydır. Ayrıntı: [TURAN sensor/GNSS design](../03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md).

## Advanced Extension

Minimum ön RGB + LiDAR kalibrasyonu ve renkli nokta bulutu mevcut core gereksinimidir. Çoklu kamera/panorama ve semantic enrichment ürün hedefi/ileri aşamadır; okul yazılım gösteriminde tamamlanmış kabul edilmez.

## Future Vision

Drone Dock, autonomous drone ve robot arm gelecekteki ürün/modül araştırma fikirleridir; mevcut SDP kabul kapsamına girmez. Mine-aware survey current core'dur, fakat sistem yalnız indications/suspected hazards ve candidate routes raporlar; cleared land, confirmed mines veya human-safe routes iddiası kurmaz.

## Brand

TURAN Robotics güncel ekip markasıdır; BÖRÜ tarihsel ad olarak kalır. `IKA` repository adıdır.
