# rover_hazard

Suspected-hazard keep-out zones (MVP R14, simulation-first; ADR "R14 dilim 1").

- `hazard_zone_manager`: `/perception/ground_anomalies` (`GroundAnomalyArray`, suspected indications from any producer) → `/mapping/hazard_zones` (`HazardZoneArray`, `SUSPECTED_HAZARD`, latched) and the Nav2 KeepoutFilter inputs `/rover_hazard/keepout_mask` (`OccupancyGrid`, 100 inside zones, -1 elsewhere so unobserved ground is never turned into free space) and `/rover_hazard/costmap_filter_info` (`CostmapFilterInfo`, keep-out type), both latched. `/rover_hazard/*` is a private namespace (`compatibility/topic_contract.yaml`): only the Nav2 KeepoutFilter consumes it; `/mapping/hazard_zones` is the contract output.
- A zone is a circle (the anomaly's `position_uncertainty_m` + `zone.margin_m`) published as a circumscribed polygon. Zones only grow: the rover never shrinks or removes a suspected zone; reclassification is an authority process (`HazardZone.msg`).
- Policy: `config/hazard_simulation.yaml` (`hazard-policy-v0.1`, all placeholders).
- Tests: `test/test_hazard_core.py` (zone geometry, grow-only, mask), `test/test_hazard_node.py` (ROS graph, no simulator); Gazebo `rover_bringup/test/test_sim_hazard.py` (EXP_HAZARD_001).
- Consumers: Nav2 global/local costmaps (`keepout_filter`), `rover_survey` (zones are planning obstacles; their cells are reported as keep-out, never scanned).

A suspected zone is not a confirmed mine, and ground outside it is never "safe".
