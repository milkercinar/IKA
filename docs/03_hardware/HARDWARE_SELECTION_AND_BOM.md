# Hardware Selection and BOM Standard

Status: Active partial-inventory process. A physical tank/drive/battery/Jetson/RC/ESP32 set is reported present but not exact-verified; advanced sensors and external power/mast parts remain requirement-only. Read [CURRENT_HARDWARE_STATE.md](CURRENT_HARDWARE_STATE.md) first.

This process applies both to inherited/existing platform identification and future procurement. Existing physical possession does not waive datasheet, safety, CAD or acceptance gates. Target arrival dates are not order/receipt evidence; software continues through Fake/Gazebo/replay in parallel.

2026-11-04 ürün adayları [TURAN_SENSOR_AND_GNSS_DESIGN.md](TURAN_SENSOR_AND_GNSS_DESIGN.md) içinde RoboSense Airy 96 ve Holybro H-RTK Unicore UM982 olarak incelenir; 3–4 ön RGB kamera ve çevre panorama düzeni yalnız seçenek, sayısı/lensi/örtüşmesi TBD'dir. İlk çıkarılabilir görev modülü [module_standard.md](../09_modules/module_standard.md) içindeki zemin araştırma hedefidir. Bu adaylar `selected`/`ordered`/`received` statüsü değildir; `config/hardware/bom.yaml` yalnız kanıt ve kabul süreciyle güncellenir. Modül konektörü, CAN/ESP32 veya EEPROM seçimi, heading/correction kaynağı, Airy montaj onayı ve kamera senkronu H1-H3 incelemelerine dahildir.

## Selection Gates

1. **H0 — Requirements:** mission, payload, terrain, speed/runtime, compute, sensing, environmental, budget and delivery constraints are written. Unknown numeric targets remain TBD.
2. **H1 — Candidate evidence:** at least one documented candidate per required subsystem; datasheet, supplier, price/lead time and integration risks recorded.
3. **H2 — Cross-discipline review:** Oğuzhan reviews ROS/compute/control compatibility; Ahmet reviews dimensions/mass/mount/manufacturability; AI reviews camera/compute needs; Nisa reviews all power/safety/electrical-interface items.
4. **H3 — Selection freeze:** exact manufacturer/part number and revision are accepted in `config/hardware/bom.yaml`. “Similar product” is not a frozen selection.
5. **H4 — CAD handoff:** approved datasheets, native/STEP CAD where licensed, mounting drawing, keep-out/cable/thermal constraints and BOM revision go to Mechanical.
6. **H5 — Receipt and verification:** ordered hardware is physically received; labels, dimensions, mass, connectors and condition are checked. Differences create a BOM/CAD/digital-twin revision, never a silent substitution.

## Required Baseline Categories

- Tracked chassis/track and suspension architecture.
- Motors, gearboxes, encoders and motor drivers.
- Battery, BMS, service isolation, external keyed control, main contactor, physical E-stop, main/branch fusing, external charge port/interlock and DC-DC conversion.
- Embedded compute, storage and thermal solution.
- One 4D/3D LiDAR.
- IMU and GNSS/RTK receiver/correction path plus two onboard antenna mounts.
- Minimum one front RGB camera and evidence for any additional cameras.
- Network/field communication equipment plus separate mast/feed-through.
- Rigid LiDAR-camera calibration mast and external service panel.
- Enclosures, connectors, cable families and essential safety hardware.
- Ground-detector head/controller, output access, effective swath/height, health/self-test, calibration/test evidence and integration accessories.
- Çıkarılabilir ön modül mekanik kilidi/algısı, ayrı sigortalı güç, güvenli ayırma, kimlik/health verisi ve kablo-konektör standardı; sabit platform donanımı modüle taşınmaz.

## Required Candidate Fields

For every candidate record: subsystem ID, manufacturer, exact part number/revision, datasheet URL/file, functional requirements, dimensions, mass, voltage/current/power, interface/protocol, connector, environmental rating, ROS 2 Humble/Jetson support, timestamp/sync capability, CAD availability/license, supplier, cost, lead time, alternatives, risks, reviewer and decision status.

Unverified marketing claims are not specifications. Missing fields are `TBD`, not estimates disguised as facts.

## Decision Authority

| Area | Responsible review |
| --- | --- |
| System mission, ROS, compute, sensor/control compatibility | Oğuzhan Elmas |
| Packaging, mount, weight, structure and manufacturability | Ahmet Bağcı |
| Mechanical execution and module integration support | Sümeyye Sultan Çetinkaya under Ahmet's mechanical team |
| Detection/segmentation and camera/Jetson workload | İlker + Baran |
| Ground link/backend implications | Zeynep |
| Power distribution, battery, protection, E-stop and wiring | Nisa Koyak |
| Academic/scope review | Tuna Çakar |

Battery, motor-power, BMS, fuse, wire, E-stop and ground-detector electrical/EMI selections may be shortlisted but may not be safety-frozen without Nisa's review and accepted evidence. Detector mechanical/head coverage also requires Ahmet review; signal/data/test suitability requires Oğuzhan and the named AI task owner. Procurement authority, budget and sponsor process remain project-management TBDs.

## Change Control

The BOM revision is referenced by CAD, Xacro and experiment records. A component substitution requires impact review for geometry/mass/CoG, power/thermal, connector/protocol, driver/topic/frame, simulation plugin/parameters, calibration, cost and lead time. Accepted substitutions update BOM, CAD handoff, digital-twin manifest, affected contracts and worklogs together.
