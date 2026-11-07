# Missing / Unfinalized Components

This is a requirements-gap list, not an approved shopping list or procurement evidence. Existing tank/drive/battery/Jetson/RC/ESP32 items are tracked separately as reported-present/unverified. Software remains simulation-primary while physical platform pre-integration proceeds through safety gates.

Güncel aday inceleme sırası: [Airy 96/UM982 ve RGB yerleşimi](TURAN_SENSOR_AND_GNSS_DESIGN.md), [çıkarılabilir modül standardı](../09_modules/module_standard.md). Airy 96, UM982, modül CAN/ESP32 veya panorama kamera sayısı bu listede “selected” anlamına gelmez.

| Hardware | Priority | Status |
| --- | --- | --- |
| Existing chassis/track identity and condition | High | Physically present; measurements/model/condition verification TBD |
| Existing motors + drivers + possible encoders | High | Physically present motors/drivers; identity/protocol/limits and encoder presence TBD |
| Existing battery + BMS/DC-DC state | High | Battery present; chemistry/ratings/condition/BMS/rails TBD |
| Key switch + main contactor + physical E-stop | High | Required; topology/models/ratings and acceptance TBD |
| Main/branch fuse coordination and harness | High | Required; ratings/wire/connectors TBD |
| External charge port + compatible charger + interlock | High | Required; charge/drive exclusion and protection TBD |
| Existing Jetson integration | High | Orin NX 16 GB present; carrier/JetPack/storage/cooling/power TBD |
| Exact 4D/3D LiDAR model | High | Model and procurement TBD |
| Ground/mine detector head + controller | High | Model, count, output protocol, swath/height, health and procurement TBD; one-head-first preference |
| GNSS/RTK | High | Model/receiver/correction TBD; two onboard antenna mounts required |
| IMU | High | Model/integrated-source TBD |
| RGB camera set | High | Count/model/lens/interface/sync TBD; front camera is minimum contract |
| Private-network modem/field link | High | Technology/hardware/operator TBD; separate communication mast/feed-through required |
| Sensor/antenna mast assembly | High | LiDAR-camera calibrated mast, two GNSS antenna masts and separate comms structure TBD |
| NVMe storage | Medium/High | Capacity/endurance TBD |

Additional cameras beyond the minimum front camera are not frozen. Mechanical provision may be multi-position, but active frames/topics/count require evidence and ADR. Selection follows [HARDWARE_SELECTION_AND_BOM.md](HARDWARE_SELECTION_AND_BOM.md), [GROUND_DETECTOR_REQUIREMENTS.md](GROUND_DETECTOR_REQUIREMENTS.md) and [PHYSICAL_PLATFORM_INTEGRATION_ARCHITECTURE.md](PHYSICAL_PLATFORM_INTEGRATION_ARCHITECTURE.md). Never invent a model or electrical value.
