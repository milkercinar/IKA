# rover_bringup

Integrated launch/config composition for fake, Gazebo and physical modes.

Status: skeleton. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Bringup selects exactly one localization mode/TF owner and the complete velocity chain. Mapping/SLAM-localization uses SLAM Toolbox `map -> odom`; future GNSS-global mode disables that TF and uses the global filter. No launch may bypass mux/smoother/Collision Monitor or create a second `/cmd_vel` publisher.
