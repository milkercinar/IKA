# rover_vehicle

Safe velocity command adapter, watchdog and physical/simulated driver boundary.

Status: skeleton. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Consumes only final `/cmd_vel` from Collision Monitor, applies watchdog and selected-hardware limits, then calls a private simulation or motor/MCU adapter. Exact driver output remains TBD until hardware selection. Physical E-stop is independent of ROS.
