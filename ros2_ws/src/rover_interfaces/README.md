# rover_interfaces

Custom interfaces only when standard ROS messages cannot satisfy a reviewed requirement.

Status: ROS contract 1.2 interface definitions. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Custom interfaces are justified for the mine-aware area-survey evidence model because standard messages do not represent detector health/normalized readings, multi-state survey evidence, uncertainty-aware anomaly zones or a bounded coverage action without semantic abuse.

- `GroundDetectorReading`: vendor-neutral, normalized detector adapter output.
- `GroundAnomaly[Array]`: map-localized indication; never a confirmed mine.
- `HazardZone[Array]`: planner/GCS zones with explicit classification.
- `SurveyGrid`: evidence state (`scanned_no_indication` is not safe/cleared).
- `SurveyStatus`: continuous survey progress.
- `SurveyArea`: long-running local-map polygon action.

The exact fields are frozen with ROS contract 1.4.0 (unchanged since 1.2). Fake/Gazebo/Physical sources keep the same meanings. Device raw protocol and calibration coefficients remain adapter/config details until hardware is accepted.

