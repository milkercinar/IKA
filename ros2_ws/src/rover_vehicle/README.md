# rover_vehicle

Safe velocity command adapter, watchdog and physical/simulated driver boundary.

Status: skeleton. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Consumes only final `/cmd_vel` from Collision Monitor, monitors canonical `/sensors/lidar/scan` freshness, applies fail-safe command/LiDAR interlocks and selected-hardware limits, then calls a private simulation or motor/MCU adapter. Humble Collision Monitor ignores stale sources, so this downstream interlock is mandatory before any nonzero physical actuation. Exact timeouts and driver output remain TBD until hardware selection and controlled tests. Physical E-stop is independent of ROS.
