# Hardware Inventory

Status date: 2026-10-25. Current mode: `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`.

Oğuzhan has reported a partial physical platform. Exact labels/revisions/condition are not yet repository-verified, so present items remain `reported_present_unverified`. Planned sensor/power/mast categories are not products selected, ordered or received.

2026-11-04 ürün adayları: RoboSense Airy 96 ana LiDAR, Holybro H-RTK Unicore UM982 çift antenli GNSS, çoklu RGB/panorama düzeni ve çıkarılabilir zemin araştırma modülü. **Hiçbiri seçilmiş/teslim alınmış/kurulmuş olarak doğrulanmadı.** Kullanıcı notundaki PilCo 24 V 42 Ah, Crucial P2 SSD, STM32, MT6701, FlySky FS-i6S/FS-iA10B ve ALFA Wi-Fi model ipuçları exact envanter kanıtı değildir; etiket, fatura ve ölçümle doğrulanmadan aşağıdaki durumları değiştirmez. [TURAN tasarım kaynağı](TURAN_SENSOR_AND_GNSS_DESIGN.md).

## Confirmed Project-Owned Hardware

| Hardware | Status | Note |
| --- | --- | --- |
| Tracked tank/chassis | Reported present / unverified | Exact model, geometry, condition and as-built revision TBD |
| Motors and motor drivers | Reported installed / unverified | Exact models, wiring, protocol and limits TBD; encoder presence not confirmed |
| Battery | Reported present / unverified | Chemistry, voltage, capacity, BMS and condition TBD; do not energize by assumption |
| Embedded compute | Reported present / unverified | NVIDIA Jetson Orin NX 16 GB; carrier, storage, cooling and JetPack TBD |
| Manual RC | Reported present / unverified | FlySky i6 transmitter + receiver; exact receiver and override/control policy TBD |
| ESP32/misc components | Reported present / unverified | Exact boards, quantities, revisions and assigned functions TBD |
| One 4D/3D LiDAR | Not present / requirement only | Exact future model and all physical properties TBD |
| Ground/mine detector head + controller | Not present / requirement only | One logical head preferred for first evaluation; model/count/interface/performance TBD |
| IMU | Not present / requirement only | Future model/integration TBD |
| GNSS/RTK | Not present / requirement only | Receiver/correction path TBD; two onboard antenna-mast positions required |
| RGB camera set | Not present / requirement only | Count/model/interface/lens/FOV TBD; minimum front camera contract remains active |
| Field network equipment | Not present / requirement only | Future coverage/operator/security choice TBD |
| Key switch, contactor, E-stop and fusing | Not confirmed / requirement only | Nisa-owned design; functions remain separate and exact ratings TBD |
| External charge port/charger/interlock | Not confirmed / requirement only | Protected external access and no-drive-while-charging behavior required |
| LiDAR-camera / dual-GNSS / communication mast system | Not fabricated / requirement only | Ahmet-led CAD/as-built; exact envelopes and RF/FOV constraints TBD |

“Reported present”, “candidate”, “ordered”, “received” and “verified” are different states. Reported presence does not prove exact identity or safe operation. No AI may infer arrival of planned sensors from a target date, old plan, generic photo or proposed architecture.

## Inventory Data Required

For each received item record photos/labels, manufacturer/part number/serial, datasheet/manual, supplier/date, connector/power, protocol, ROS 2 driver, dimensions/mass, CAD source, condition and responsible owner in `config/hardware/bom.yaml`. Detector records additionally require head/controller topology, output access, effective swath/height constraints, health/self-test and calibration/test documentation. Until receipt, procurement status and selection evidence are recorded instead of measurements.
