# AI_INSTRUCTIONS_ALT.md

Read [AGENTS.md](AGENTS.md) and [AI_CONTEXT.md](AI_CONTEXT.md) first. Then read Project Status, canonical System Architecture, canonical Interface v1, [mine-aware survey scope](docs/00_overview/MINE_AWARE_AREA_SURVEY.md), the person's role onboarding document and the relevant workspace records.

Open/update the workspace task loop, preserve user changes and validate proportionally. Do not alter Humble/Jammy/Fortress/CycloneDDS or canonical interfaces without an accepted ADR.

Current core includes 3D mapping, minimum front-camera RGB colorization and bounded mine-aware survey. A detector indication is only `suspected_hazard`; no-indication/traversal never proves safe, cleared or mine-free. Physical detector and major sensors remain absent/TBD, so preserve Fake/Gazebo/replay parity while the reported-present chassis/drive/compute platform goes through controlled pre-integration.
