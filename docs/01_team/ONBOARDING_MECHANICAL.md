# Sümeyye — Mechanical Design & Module Integration Onboarding

Read root context/status, System Architecture, Gazebo Rover Spec, `compatibility/frames.yaml`, `hardware_interfaces.yaml`, sensor layout and mechanical integration docs.

Current responsibility is the core rover: measured chassis geometry/mass, sensor and electronics mounts, cable routes, collision envelope, serviceability and weight distribution. Current mounts cover one LiDAR, one front RGB camera, IMU, GNSS/RTK and encoder/vehicle hardware. Archived modules are not current work.

Mechanical work supplies Oğuzhan with measured transform proposals, units, CAD revision, mass/inertia evidence and mesh export revision. It does not invent or rename TF frames. Physical transforms remain TBD until measured and reviewed; simulation-only values are labeled.

Before work, coordinate through `_shared/ACTIVE_TASK.md` when touching common description/mesh files. At completion append `_shared/WORKLOG.md` or the agreed owner workspace, update relevant status, and create a handoff to Rover Core containing CAD/source revision, measurements, validation, unresolved issues and next step.
