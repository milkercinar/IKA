# Handoff - Elektrik / Elektronik

## Açık Teslimler

### Ground-detector electrical/EMI requirement matrix

- Status: OPEN_REQUIREMENTS_ONLY
- Gönderen: Shared mine-aware architecture
- Beklenen alıcı: Nisa Koyak
- İstenen çıktı: Unknown-input template for detector power/interface/isolation, grounding/shielding/EMI, harness/connectors, health/self-test and possible multi-head cross-talk.
- Gerekli giriş: Current logical contract now; exact calculations/values wait for accepted detector datasheet/model.
- Mevcut durum: Simulation-primary physical pre-integration; partial platform reported-present/unverified, detector and exact electrical BOM absent/TBD.
- Kabul ölçütü: TBD fields are explicit; no invented values/procurement approval; handoff needs to Oğuzhan/Ahmet are revisioned.
- Sonraki adım: Open a Nisa-owned `feature/electrical-ground-detector-requirements` task when assigned.

### Future exact BOM / component evidence -> Electrical review

- Status: BLOCKED_WAITING_INPUT
- Gönderen: Rover Core / project hardware selection
- Beklenen alıcı: Nisa Koyak
- İstenen çıktı: Power/safety/interface review, schematic/harness inputs and electrical acceptance plan
- Gerekli giriş: Accepted BOM revision, datasheets, load/current profiles, motor/driver/compute/sensor candidates, runtime/environment targets and mechanical packaging constraints
- Mevcut durum: Partial platform reported-present/unverified; exact electrical BOM, protection design and acceptance evidence yok.
- Kabul ölçütü: Nisa input revision'ı kaydeder, açık TBD'leri listeler ve ayrı `ACTIVE_TASK.md` açar.
- Sonraki adım: Oğuzhan canonical hardware state'i değiştirmeden exact değer dondurma veya energization çalışması başlatma.

## Kapanan Teslimler

### 2026-10-16 - Unassigned electrical owner -> Nisa Koyak

- Status: CLOSED
- Kaynak: `workspaces/_unassigned/HANDOFF.md`
- Sonuç: Rol sahibi atandı; teknik tasarım/donanım seçimi henüz yapılmadı.
