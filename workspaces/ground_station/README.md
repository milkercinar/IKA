# Ground Station Workspace

Owners: Zeynep Çakır + Baran Azabağaoğlu. Every task names the actual owner; personal AI worklogs remain separate.

Daily development runs natively on macOS: frontend, FastAPI, MQTT/WebSocket, database/map and Fake Rover. Full local ROS 2/Gazebo GUI is not required. Gazebo integration uses private Tailscale to the Gateway on Ubuntu; full build access uses VS Code Remote SSH.

Implement map target, mission/status, telemetry, front video endpoint, detections, logs/history against Interface v1. Do not create frontend-only schemas or use raw DDS as the remote architecture. Video is WebRTC/RTSP, not MQTT.

Start with `docs/01_team/ONBOARDING_ZEYNEP.md`, [CONTRACT_USAGE.md](CONTRACT_USAGE.md), `docs/07_ground_station/GROUND_STATION_API.md`, `FAKE_ROVER_ARCHITECTURE.md` and canonical Interface v1.

Every AI session must update `ACTIVE_TASK.md`, `STATUS.md`, append `WORKLOG.md`, and create/update `HANDOFF.md` when another area is needed before it ends.
