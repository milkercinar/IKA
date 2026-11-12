# Nisa Koyak — Elektrik / Elektronik Onboarding

**Yetki:** Nisa kendi elektrik tasarımı, hesap, test planı ve dokümantasyonunu Oğuzhan'ın günlük onayını beklemeden ilerletir. Gerçek enerjilendirme/hareket, satın alma ve güvenlik kabulü kendi kanıt ve yetkili insan kapılarını korur. [Karar yetkisi](DECISION_AUTHORITY.md).

Role owner: Nisa Koyak. Scope: rover power architecture, electrical safety, battery/BMS/DC-DC, protection, E-stop, wiring/connectors, grounding/EMI, electrical schematics and bench acceptance planning.

## TURAN elektrik ve modül handoff'u (2026-11-04)

[Ürün mimarisi](../00_overview/TURAN_PRODUCT_ARCHITECTURE.md), [Airy/UM982/RGB tasarımı](../03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md) ve [modül standardı](../09_modules/module_standard.md) üzerinden ana platform ile ön modülün güç/veri sınırını ayrı çiz. Modül için korumalı ayrı branch, de-energized tak/çıkar, kilit/enerji interlock'u, CAN transceiver/topoloji veya kimlik EEPROM'u ve gerekiyorsa ayrı yüksek bant genişliği hattı değerlendir; ESP32 stok bildirimi modül MCU seçimi değildir. LiDAR/kamera güç/EMI ve iki GNSS koaksiyelini mast ile birlikte Ahmet'e handoff et; Oğuzhan'a güvenli modül profil ve arıza durumlarını ver. Mevcut anahtarlı kontrol, kontaktör, sigorta, charge-drive interlock ve fiziksel E-stop gereksinimlerini zayıflatma. Exact voltaj/akım/pinout, CAN bitrate/ID, konektör ve UM982/Airy beslemesi etiket/datasheet/ölçüm öncesi TBD'dir; sim testleri elektrik kabulü değildir.

## Mandatory Read Order

Read `AGENTS.md`, `AI_CONTEXT.md`, `PROJECT_STATUS.md`, `docs/03_hardware/CURRENT_HARDWARE_STATE.md`, `HARDWARE_SELECTION_AND_BOM.md`, `GROUND_DETECTOR_REQUIREMENTS.md`, `power_architecture.md`, `docs/16_safety/battery_electrical_safety.md`, `docs/16_safety/MINE_AWARE_SURVEY_SAFETY.md`, `compatibility/hardware_interfaces.yaml`, `config/hardware/bom.yaml`, then all records under `workspaces/electrical_electronics/`. Resolve Nisa through `people/registry.yaml` and read `people/nisa_koyak/PROFILE.md` plus `people/nisa_koyak/AI_WORKLOG.md`.

## Current State Gate

Current mode is `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`. Battery, mounted motors/drivers, Jetson, FlySky i6 and ESP32-class stock are `reported_present_unverified`; this does not verify chemistry, voltage/current rating, pinout, protection, receiver, driver protocol or fitness. Major sensors/detector/network and the required external safety/charging components are absent or unconfirmed. Exact values stay `TBD` until nameplate/datasheet/measurement evidence is recorded.

Nisa may inspect/identify de-energized existing parts, prepare the as-is electrical diagram, power budget with unknown inputs, selection evidence and acceptance procedures. Energization or propulsion remains blocked until protection and interlocks are reviewed. Placeholder values are non-canonical and never authorize procurement/fabrication/energization.

## Ownership Boundary

- Nisa owns electrical requirements, schematics, power/safety review, harness/connectors, grounding/EMI and electrical acceptance evidence.
- Nisa designs/reviews the external metal keyed master-control circuit, main contactor/coil suppression, battery-side main fuse, coordinated/labeled branch fuses, service disconnect, physical E-stop and protected/polarized external charge port. The key switch is a control input; it is not assumed to carry traction current.
- Nisa defines charger-battery-BMS compatibility and a hardware-backed propulsion-disable-while-charging interlock; charge connector state is reflected through existing vehicle diagnostics rather than an invented public topic.
- Oğuzhan owns Rover Core, ROS/embedded software integration and coordinates hardware/BOM state. Motor/MCU/sensor electrical interfaces require joint review.
- Ahmet's mechanical team owns packaging/CAD; Nisa supplies keep-outs, cable bend/service needs, cooling, sealing, external panel and connector-access constraints. Nisa/Ahmet jointly review panel/mast feed-through positions before fabrication.
- Physical E-stop is independent of ROS. Software stop and Collision Monitor cannot replace it.
- Nisa does not rename ROS topics/frames, create a second motor command path or expose DDS remotely.
- For LiDAR/cameras, two GNSS antenna masts, communication mast and ground detector Nisa owns regulated power, protection, grounding/shielding, data/power separation, coax/harness/feed-through and EMI review. She does not invent calibration, signal thresholds or anomaly semantics.
- Simulation can validate logical states and fault handling, never certify electrical safety.

## Git Delivery

On a clean session run `bash scripts/sync_develop.sh`, then use `feature/electrical-*`. Repository-managed requirements, diagrams, BOM review metadata and test plans reach `origin/develop` only after review and validation. Electrical work never pushes directly to `main`; credentials, serial numbers and private supplier data are not committed.

## Mandatory End-of-Task Record

Open/update `workspaces/electrical_electronics/ACTIVE_TASK.md`. At completion update `STATUS.md`, append `WORKLOG.md`, and record handoffs to Rover Core/Mechanical. Prepend the complete task record to `people/nisa_koyak/AI_WORKLOG.md`, separating Nisa as human owner from the AI/tool that performed repository work. Record component/BOM revision, assumptions and TBDs, calculations/artifacts, files, inspections/tests run and not run, Git delivery and exact next step. Cross-cutting interface or safety changes require synchronized ADR, canonical docs, configs and tests.
