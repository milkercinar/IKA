# Hardware Inventory

Status date: 2026-10-07.

## Confirmed Project-Owned Hardware

| Hardware | Status | Note |
| --- | --- | --- |
| Tracked rover chassis | Not available / not selected | Requirements and candidate comparison pending |
| Motors, encoders and motor drivers | Not available / not selected | Torque/speed/control/power requirements pending |
| Battery, BMS and power conversion | Not available / not selected | Electrical owner and safety review required before freeze |
| Embedded compute / Jetson | Not available / not selected | Exact board and JetPack stack pending |
| One 4D/3D LiDAR | Not available / not selected | Exact model, ROS support, FOV/range/rate and supplier pending |
| IMU | Not available / not selected | Integrated versus separate unit pending |
| GNSS/RTK | Not available / not selected | Receiver/antenna/correction path pending |
| Front RGB camera | Not available / not selected | Interface, lens/FOV and Jetson compatibility pending |
| Field network equipment | Not available / not selected | Coverage/operator/security requirements pending |

“Candidate”, “ordered” and “available” are different states. A component becomes available only after its exact model and physical possession are confirmed. No AI may infer ownership from an old plan, generic photo or proposed architecture.

## Inventory Data Required

For each received item record photos/labels, manufacturer/part number/serial, datasheet/manual, supplier/date, connector/power, protocol, ROS 2 driver, dimensions/mass, CAD source, condition and responsible owner in `config/hardware/bom.yaml`. Until receipt, procurement status and selection evidence are recorded instead of measurements.
