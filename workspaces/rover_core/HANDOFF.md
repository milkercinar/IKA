# Handoff - Rover Core

## Açık Teslimler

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
- Mevcut doğrulama: No BOM/CAD/physical rover exists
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
