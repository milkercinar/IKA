# Handoff - Ortak Entegrasyon

## Açık Entegrasyon Teslimleri

### 2026-10-02 - Humble/Fortress Target Container Smoke Test

- Status: OPEN
- Kaynak alan: Architecture Freeze / development environment
- Hedef alan: Rover Core; Oğuzhan
- Koordinatör: Oğuzhan veya açıkça atanacak entegrasyon koordinatörü
- Interface/sürüm: Architecture Freeze v0.1; ROS contract 1.1.1; MQTT schema 1.0.0
- Teslim edilen çıktı: Ubuntu 24.04.4 host + Jammy/Humble/Fortress container files, exact registries, package skeletons and target image
- Tamamlanan kısım: Host Jazzy leak fixed by hard-pinning Compose `ROS_DISTRO=humble`; `ika-dev-sim` built; all ten package skeletons built inside Humble; Fortress 6.18.0 headless empty world passed
- İstenen eylem: Implement minimum canonical rover launch/model, then verify spawn + `/clock` + exclusive TF ownership + canonical sensor topics using `SIMULATION_SMOKE_TEST.md`
- Doğrulama: Target image/package/headless server evidence recorded on 2026-10-07; no rover launch exists yet
- Kabul ölçütü: Canonical model spawn/clock/TF/sensor topics pass inside Humble container and result is logged under Rover Core and Shared worklogs; command authority is a separate handoff below
- Sonraki adım: Rover Core opens a feature task for minimum kinematic digital twin; this handoff closes only after launch-level acceptance

### 2026-10-07 - Nav2 Command Authority Acceptance

- Status: OPEN
- Kaynak alan: ROS contract 1.1 / command safety chain
- Hedef alan: Rover Core; Oğuzhan
- Koordinatör: Oğuzhan Elmas
- Interface/sürüm: ROS contract 1.1.1; MQTT schema unchanged at 1.0.0
- Teslim edilen çıktı: Canonical custom Humble launch, simulation-only control config and runtime publisher checker
- İstenen eylem: Run the canonical navigation stack with valid map/TF/scan prerequisites; exercise normal and recovery behavior plus authorized teleop
- Doğrulama: Package build, required launch-argument resolution and live ROS publisher graph passed in target Humble image; forbidden namespace was rejected and every expected publisher was global. Reproducible diagnostic confirmed stale scan is ignored and nonzero command passes in Humble. Normal navigation/recovery/teleop and downstream fail-safe stopping have not run because canonical rover/map/TF/scan and vehicle gate are not implemented
- Kabul ölçütü: `check_velocity_authority.py --full-chain` passes with every publisher in namespace `/`; `/cmd_vel` has exactly one publisher (`collision_monitor`); spin/backup cannot bypass the chain; downstream vehicle gate stops stale command/LiDAR cases
- Sonraki adım: Complete minimum digital twin and `rover_vehicle` freshness-gate prerequisites, then execute `CONTROL_CHAIN_ACCEPTANCE.md`

### 2026-10-07 - Future Hardware Requirements/BOM -> Mechanical CAD

- Status: BLOCKED_WAITING_INPUT
- Kaynak alan: Rover Core / hardware selection
- Hedef alan: Mechanical; Ahmet Bağcı and assigned team
- Koordinatör: Oğuzhan Elmas
- Interface/sürüm: Hardware BOM revision TBD; REP-103/frame contract frozen
- Teslim edilen çıktı: Selection and CAD-handoff process/templates only; no selected parts yet
- İstenen eylem: No action in the current simulation-only period. After Oğuzhan explicitly activates the future hardware phase, freeze exact BOM after cross-review, hand component evidence to Ahmet, then receive canonical CAD/mesh/production package.
- Doğrulama: Documentation and structured config parse passed; no hardware/CAD/fabrication exists
- Kabul ölçütü: Exact accepted BOM and per-component input package recorded; Ahmet opens mechanical task and acknowledges revision
- Sonraki adım: Continue simulation. Wait for Oğuzhan's explicit hardware-state change; only then open H0/candidate work. Nisa Koyak must review power/safety/electrical interfaces before any future H3 freeze.

## Kapanan Teslimler

### 2026-10-09 - GitHub Branch Protection

- Status: CLOSED
- Kaynak alan: Shared Git/release workflow (`GIT-RELEASE-WORKFLOW-006`, commit `fed37be`)
- Hedef alan: Oğuzhan Elmas; repository administrator
- Uygulayan: Oğuzhan Elmas, GitHub web arayüzünden. ekibin `gh api` ile ayar değiştirmesi izin sisteminde engellendi; ekip yalnız API'den geri okudu.
- Doğrulanan durum: `main` — required check `validate` (strict), PR required (0 approvals), conversation resolution, force-push/deletion blocked, admin enforcement off. `develop` — required check `validate` (non-strict), PR not required, force-push/deletion blocked. Default branch `develop`.
- Kabul ölçütü notu: Ayarlar API'de doğrulandı. CI kapısı ilk gerçek ekip PR'ında gösterildi: İlker'in PR #1'i (`feature/ai-env-pin`) `validate` yeşil olarak `develop`a merge edildi (`7a9beeb`, 2026-10-09).
- Kayıt: `docs/04_software/GIT_WORKFLOW.md` "Verified GitHub State (2026-10-09)"

### 2026-10-02 - Ubuntu / ROS 2 / Gazebo Version Matrix

- Status: CLOSED
- Karar: Linux host Ubuntu 24.04.4 LTS amd64; runtime Ubuntu 22.04 Jammy container; ROS 2 Humble; Gazebo Fortress; CycloneDDS
- Kayıt: `DECISIONS.md`, `compatibility/versions.yaml`, `compatibility/host_profiles.yaml`
- Not: Version choice is closed; only target runtime smoke test remains open above.

## Kayıt Şablonu

- Status: OPEN / ACCEPTED / CLOSED / BLOCKED
- Kaynak alan:
- Hedef alan:
- Koordinatör:
- Interface/sürüm:
- Teslim edilen çıktı:
- Doğrulama:
- Kabul ölçütü:
- Sonraki adım:
