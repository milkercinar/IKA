# Ground Station Workspace

Owner: Zeynep Çakır. Baran returned to AI/Perception on 2026-10-16.

Daily development runs natively on macOS: frontend, FastAPI, MQTT/WebSocket, database/map and Fake Rover. Full local ROS 2/Gazebo GUI is not required. Gazebo integration uses private Tailscale to the Gateway on Ubuntu; full build access uses VS Code Remote SSH.

Implement map target and survey polygon, separate 3D/traversability/survey-state/suspected-hazard/candidate-route layers, mission/status, telemetry, front video endpoint, detections and logs/history against Interface v1. Do not create frontend-only schemas or use raw DDS as the remote architecture. Video and point clouds are not MQTT payloads.

Start with `docs/01_team/ONBOARDING_ZEYNEP.md`, [CONTRACT_USAGE.md](CONTRACT_USAGE.md), `docs/07_ground_station/GROUND_STATION_API.md`, `FAKE_ROVER_ARCHITECTURE.md` and canonical Interface v1.

Every AI session must update `ACTIVE_TASK.md`, `STATUS.md`, append `WORKLOG.md`, and create/update `HANDOFF.md` when another area is needed before it ends.
