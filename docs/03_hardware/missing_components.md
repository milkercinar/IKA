# Missing / Unfinalized Components

This is a future requirements-gap list, not an inventory, shopping list already approved by Oğuzhan, or evidence of procurement. Every item is physically absent. Current implementation proceeds in simulation until Oğuzhan updates the canonical hardware state.

| Hardware | Priority | Status |
| --- | --- | --- |
| Tracked chassis / track system | High | Model and geometry TBD |
| Motors + encoders + motor drivers | High | Model, sizing, protocol and limits TBD |
| Battery + BMS + DC-DC + E-stop chain | High | Nisa Koyak safety review required; models/values TBD |
| Embedded compute / Jetson | High | Board and JetPack compatibility TBD |
| Exact 4D/3D LiDAR model | High | Model and procurement TBD |
| Ground/mine detector head + controller | High | Model, count, output protocol, swath/height, health and procurement TBD; one-head-first preference |
| GNSS/RTK | High | Model TBD |
| IMU | High | Model/integrated-source TBD |
| Front RGB camera | High | Model/lens/interface TBD |
| Private-network modem/field link | High | Hardware/operator TBD |
| NVMe storage | Medium/High | Capacity/endurance TBD |

No stereo/surround/top camera is required for current scope. Selection follows [HARDWARE_SELECTION_AND_BOM.md](HARDWARE_SELECTION_AND_BOM.md) and [GROUND_DETECTOR_REQUIREMENTS.md](GROUND_DETECTOR_REQUIREMENTS.md), considering ROS 2 Humble/ARM64 integration, timestamp/synchronization, outdoor durability, power/EMI, mount, supply, cost, lead time, CAD availability and test documentation. Never invent a model or electrical value.
