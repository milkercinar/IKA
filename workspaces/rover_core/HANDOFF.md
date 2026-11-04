# Handoff - Rover Core

## Açık Teslimler

### 2026-10-16 - Synthetic detector evidence pipeline and survey consumers

- Status: OPEN
- Gönderen: Oğuzhan / Rover Core architecture
- Beklenen alıcı: İlker/Baran (named AI task owner), Zeynep, Nisa, Ahmet/Sümeyye Sultan Çetinkaya
- İstenen eylem veya karar: AI normalized-reading clustering spec; Ground Station Fake survey scenarios/UI; Electrical detector interface/EMI requirements; Mechanical generic single-head concept and later BOM-gated CAD.
- İlgili dosya/interface: ROS 1.2'de eklenen, 1.3.0'da değişmeden korunan topics/messages/action; MQTT registry 1.1; `MINE_SURVEY_ROLE_PLAN.md`
- Mevcut doğrulama: Contract/document skeleton only; no runtime or hardware test.
- Kabul ölçütü: Each role opens its own owner-named feature task and returns contract-valid evidence/handoff without renaming interfaces.
- Sonraki adım: R3 sentetik dedektör 2026-10-28'de tamamlandı; Oğuzhan R6 3B haritalama ile devam eder. AI clustering, Ground survey UI, Electrical EMI ve Mechanical mount girdileri hâlâ açık.

### 2026-10-07 - Exact BOM Package to Mechanical

- Status: BLOCKED_WAITING_INPUT
- Gönderen: Oğuzhan / Rover Core hardware-selection process
- Beklenen alıcı: Ahmet Bağcı / Mechanical
- İstenen eylem veya karar: Current action is wait/continue simulation. In a future Oğuzhan-activated hardware phase, H0-H3 gates sonrası exact component/datasheet/CAD/keep-out/thermal/cable package'ını teslim etmek; Ahmet'in canonical CAD taskını açması.
- İlgili dosya/interface: `config/hardware/bom.yaml`, `docs/03_hardware/HARDWARE_SELECTION_AND_BOM.md`, `docs/03_hardware/HARDWARE_TO_CAD_HANDOFF.md`
- Mevcut doğrulama: Process/config exists; no selected hardware or accepted BOM revision
- Kabul ölçütü: Ahmet exact BOM revision'ı kabul edip `workspaces/mechanical/ACTIVE_TASK.md` kaydını açar
- Sonraki adım: Canonical simulation-only roverı geliştir. Oğuzhan hardware state'i açıkça değiştirmeden candidate/BOM taskı açma; future power/safety choices Nisa'nın electrical review'unu bekler.

### 2026-10-07 - Canonical CAD/As-Built Back to Rover Core

- Status: BLOCKED_WAITING_UPSTREAM
- Gönderen: Ahmet Bağcı / Mechanical
- Beklenen alıcı: Oğuzhan / Rover Core
- İstenen eylem veya karar: Revisioned STEP/mesh/mass/CoG/inertia/mount transforms and later as-built deviations; import into Xacro/URDF and Gazebo behavior models
- İlgili dosya/interface: `config/mechanical/cad_handoff.yaml`, REP-103 frames, `rover_description`, `rover_simulation`
- Mevcut doğrulama: Partial tracked platform is `reported_present_unverified`; accepted exact BOM/CAD/as-built revision and component behavior evidence do not yet exist.
- Kabul ölçütü: Scale/origin/TF/collision/inertia checks and component behavior evidence pass at the declared fidelity level
- Sonraki adım: Wait for accepted BOM and Mechanical CAD task

## Kayıt Şablonu

- Status: OPEN / ACCEPTED / CLOSED / BLOCKED
- Gönderen:
- Beklenen alıcı:
- İstenen eylem veya karar:
- İlgili dosya/interface:
- Mevcut doğrulama:
- Kabul ölçütü:
- Sonraki adım:

## Kapanan Teslimler

Henüz kayıt yok.
