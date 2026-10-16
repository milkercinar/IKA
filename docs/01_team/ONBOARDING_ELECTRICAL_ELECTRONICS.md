# Nisa Koyak — Elektrik / Elektronik Onboarding

Role owner: Nisa Koyak. Scope: rover power architecture, electrical safety, battery/BMS/DC-DC, protection, E-stop, wiring/connectors, grounding/EMI, electrical schematics and bench acceptance planning.

## Mandatory Read Order

Read `AGENTS.md`, `AI_CONTEXT.md`, `PROJECT_STATUS.md`, `docs/03_hardware/CURRENT_HARDWARE_STATE.md`, `HARDWARE_SELECTION_AND_BOM.md`, `GROUND_DETECTOR_REQUIREMENTS.md`, `power_architecture.md`, `docs/16_safety/battery_electrical_safety.md`, `docs/16_safety/MINE_AWARE_SURVEY_SAFETY.md`, `compatibility/hardware_interfaces.yaml`, `config/hardware/bom.yaml`, then all records under `workspaces/electrical_electronics/`. Resolve Nisa through `people/registry.yaml` and read `people/nisa_koyak/PROFILE.md` plus `people/nisa_koyak/AI_WORKLOG.md`.

## Current State Gate

Current mode is `SIMULATION_ONLY`: no physical rover hardware, accepted exact BOM or energized electrical system exists. Nisa's appointment closes the ownership gap but does **not** select a battery, BMS, voltage, current, wire gauge, fuse, connector, motor driver or E-stop component. Architecture categories are requirements, not inventory. Exact values stay `TBD` until Oğuzhan explicitly changes the canonical hardware state and accepted component evidence is available.

Until then Nisa may prepare requirement tables, power-budget templates with unknown inputs, schematic conventions, interface/checklist drafts, simulated battery/health/fault states and test procedures. Placeholder values must be labeled non-canonical and must never authorize procurement, fabrication or energization.

## Ownership Boundary

- Nisa owns electrical requirements, schematics, power/safety review, harness/connectors, grounding/EMI and electrical acceptance evidence.
- Oğuzhan owns Rover Core, ROS/embedded software integration and coordinates hardware/BOM state. Motor/MCU/sensor electrical interfaces require joint review.
- Ahmet's mechanical team owns packaging/CAD; Nisa supplies keep-outs, cable bend/service needs, cooling and connector-access constraints after components are accepted.
- Physical E-stop is independent of ROS. Software stop and Collision Monitor cannot replace it.
- Nisa does not rename ROS topics/frames, create a second motor command path or expose DDS remotely.
- For the ground detector Nisa owns power/interface isolation, grounding/shielding/EMI, harness/connectors, health/self-test electrical source and future multi-head cross-talk review. She does not invent signal thresholds or anomaly semantics.
- Simulation can validate logical states and fault handling, never certify electrical safety.

## Git Delivery

On a clean session run `bash scripts/sync_develop.sh`, then use `feature/electrical-*`. Repository-managed requirements, diagrams, BOM review metadata and test plans reach `origin/develop` only after review and validation. Electrical work never pushes directly to `main`; credentials, serial numbers and private supplier data are not committed.

## Mandatory End-of-Task Record

Open/update `workspaces/electrical_electronics/ACTIVE_TASK.md`. At completion update `STATUS.md`, append `WORKLOG.md`, and record handoffs to Rover Core/Mechanical. Prepend the complete task record to `people/nisa_koyak/AI_WORKLOG.md`, separating Nisa as human owner from the AI/tool that performed repository work. Record component/BOM revision, assumptions and TBDs, calculations/artifacts, files, inspections/tests run and not run, Git delivery and exact next step. Cross-cutting interface or safety changes require synchronized ADR, canonical docs, configs and tests.
