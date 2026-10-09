# rover_description

Canonical URDF/Xacro and fixed sensor frame ownership.

Status: skeleton. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Canonical geometry is imported by Rover Core from Ahmet Bağcı's reviewed CAD handoff and exact BOM revision. Native CAD remains Mechanical's source; this package owns Xacro/URDF, ROS link/frame origins, visual references and simplified collision geometry. Placeholder geometry is labeled simulation-only.
