# Elektrik / Elektronik Contract Usage

TURAN modüler tasarımında [modül standardı](../../docs/09_modules/module_standard.md) ayrı korumalı güç kolu, durdurulmuş/enerjisiz modül değişimi, mekanik kilit/enerji kapısı ve CAN/alternatif kimlik veri hattı ister. Airy/UM982/kamera güç/koaksiyel/EMI için [sensör tasarımı](../../docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md) okunur. ESP32 mevcut olduğu bildirilmiş olsa da modül MCU'su seçilmiş sayılmaz; exact voltaj/pin/CAN ID ve fiziksel kabul TBD'dir.

Read `docs/03_hardware/CURRENT_HARDWARE_STATE.md`, `config/hardware/bom.yaml`, `compatibility/hardware_interfaces.yaml`, the power/safety documents and accepted ADRs before work.

- Unknown model, voltage, current, capacity, fuse, conductor, connector, thermal, EMI or timing values remain `TBD`.
- `reported_present_unverified` is never represented as selected, electrically accepted or operational hardware; absent requirements remain non-inventory.
- Required topology covers external keyed control, correctly rated main contactor, battery-side main fuse, coordinated branch fuses, independent physical E-stop, protected/polarized external charge port and hardware-backed no-drive-while-charging interlock.
- Physical E-stop and power isolation remain independent of ROS; software commands cannot bypass the safety chain.
- Electrical interface changes are coordinated with Oğuzhan; external panel, LiDAR-camera mast, two GNSS masts and communication feed-through cable/coax/EMI/sealing constraints are handed to Ahmet's mechanical team with revision/source evidence.
- Simulation-only battery/status/fault values are labeled and never treated as safety certification.
- No secrets, supplier credentials or private tokens are committed.
- Ground-detector model/protocol/power is TBD. Nisa owns future interface isolation, grounding/shielding/EMI, harness, health/self-test electrical source and multi-head cross-talk review; signal classification/ROS semantics stay with AI/Rover Core contracts.

Every task follows `docs/04_software/GIT_WORKFLOW.md`: sync cleanly from `origin/develop`, use `feature/electrical-*`, validate, then deliver to `origin/develop`; never develop directly on `main`. Close the technical records and prepend a detailed entry to `people/nisa_koyak/AI_WORKLOG.md`. The record must distinguish Nisa as human owner from the AI/tool and list assumptions, calculations, files, evidence, tests/not-run tests, Git state, risks/TBDs and the next handoff.
