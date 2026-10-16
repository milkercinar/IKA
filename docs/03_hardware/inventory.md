# Hardware Inventory

Status date: 2026-10-09. Current mode: `SIMULATION_ONLY`.

There is no project-owned/received hardware and no accepted exact BOM. This table lists future requirement categories, not products that Oğuzhan has selected or ordered. Only Oğuzhan's explicit arrival confirmation plus canonical state updates can change this status.

## Confirmed Project-Owned Hardware

| Hardware | Status | Note |
| --- | --- | --- |
| Tracked rover chassis | Not present / requirement only | Future phase; no active selection or receipt claim |
| Motors, encoders and motor drivers | Not present / requirement only | Future phase; exact requirements/models TBD |
| Battery, BMS and power conversion | Not present / requirement only | Nisa Koyak electrical/safety review required before freeze |
| Embedded compute / Jetson | Not present / requirement only | Exact future board and JetPack stack TBD |
| One 4D/3D LiDAR | Not present / requirement only | Exact future model and all physical properties TBD |
| Ground/mine detector head + controller | Not present / requirement only | One logical head preferred for first evaluation; model/count/interface/performance TBD |
| IMU | Not present / requirement only | Future model/integration TBD |
| GNSS/RTK | Not present / requirement only | Future receiver/antenna/correction path TBD |
| Front RGB camera | Not present / requirement only | Future model/interface/lens/FOV TBD |
| Field network equipment | Not present / requirement only | Future coverage/operator/security choice TBD |

“Candidate”, “ordered” and “available” are different states. A component becomes available only after its exact model and physical possession are confirmed. No AI may infer ownership from an old plan, generic photo or proposed architecture.

## Inventory Data Required

For each received item record photos/labels, manufacturer/part number/serial, datasheet/manual, supplier/date, connector/power, protocol, ROS 2 driver, dimensions/mass, CAD source, condition and responsible owner in `config/hardware/bom.yaml`. Detector records additionally require head/controller topology, output access, effective swath/height constraints, health/self-test and calibration/test documentation. Until receipt, procurement status and selection evidence are recorded instead of measurements.
