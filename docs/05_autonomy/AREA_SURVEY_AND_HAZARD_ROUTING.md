# Area Survey and Hazard-Aware Routing

Status: current core architecture; implementation not yet complete.

## Inputs and Map Products

- Core 3D map: `/mapping/points`, frame `map`.
- Nav2 baseline: `/mapping/map` plus `/mapping/traversability`; 2.5D derivation retains slope/step/clearance evidence outside the 2D occupancy raster.
- Survey state: `/mapping/survey_state`; it is evidence state, not a safety certificate.
- Hazard zones: `/mapping/hazard_zones`; consumed as keep-out/exclusion input.
- Detector readings/anomalies: `/sensors/ground_detector/reading` -> `/perception/ground_anomalies`.

The 3D SLAM is GLIM (ADR 2026-11-04, sim evidence); elevation-map and Nav2 layer implementations remain TBD until R6/R8 evidence exists. Topic semantics remain stable behind adapters.

## Mission State Machine

```text
created -> accepted -> mapping_boundary -> surveying
surveying -> replanning -> surveying
surveying -> completed | partial | failed | cancelled
```

External generic mission states remain the existing v1 enum. Survey-specific `phase` and `completion_code` carry the richer state without silently redefining `mission/status`.

## Coverage Algorithm Requirements

1. Validate a non-self-intersecting local-map polygon; global/WGS84 survey is disabled until georeference quality is accepted.
2. Build cells/lanes from detector effective swath, required overlap, rover footprint and localization uncertainty. Exact values are config/TBD, never embedded constants.
3. Prefer forward, large-radius motion. Pivot turns/reverse may sweep unobserved ground and remain disabled unless the full swept path is already validly scanned or the detector geometry covers it. Simulation interpretation (ADR 2026-11-22 R13 dilim 2d, owner review open): lane-end pivots are placed outside the polygon, on the operator-designated approach ground the rover also crosses to reach the area; that ground is never reported as scanned, and the residual risk is the operator's boundary choice, not survey evidence. Simulation interpretation (ADR 2026-11-23 R14 bölge tepkisi, owner review open): backing may also retrace ground the body itself already covered in the same mission (its own track), never a cell with an indication or inside a keep-out zone; residual risk: track deviation from localization error and devices that do not react on the first pass. That ground is still never reported as scanned. Leaving a keep-out margin may also back over approach ground outside the polygon (the transit ground above), never a zone or indication cell; a probe that ends a few degrees off its line turns back onto it in place before backing out only if that turn sweeps validly scanned ground or its own track (ADR R14, acceptance r14k revision).
4. A cell becomes `scanned_no_indication` only when pose, detector health, height/terrain and sampling criteria all pass.
5. On a normalized indication, accumulate observations, create/update a bounded `suspected_hazard` zone and replan around it.
6. Continue without per-event operator approval when a route exists entirely within allowed traversability and survey policies.
7. If no valid route exists, do not cross the zone or force the mission. Mark the subarea `unreachable`, continue other reachable regions, then finish `partial` with explicit reason.
8. Sensor/localization degradation prevents new valid coverage; it never converts unknown ground to scanned. Degraded ground is revisited like unknown ground and counts against completion. While the detector gives no valid samples the rover holds position instead of driving onto unscanned ground; it resumes when valid samples return or stops the survey `partial` with the reason (ADR 2026-11-22 R13 dilim 2c).

## Completion Semantics

`completed` means the planner exhausted all reachable cells under the configured, recorded survey policy. Ground occupied by lethal terrain and ground that no footprint-clear pose can bring under the detector under the policy are reported as unreachable (with their cause) and do not by themselves make a survey `partial`; ground the rover tried and failed to reach does (ADR 2026-11-22 R13 dilim 2b). Ground a footprint-clear probe could reach only if a suspected-hazard keep-out zone were not there is rule 7 ground: not entered, reported unreachable (`only through keep-out`) and it makes the survey `partial` (ADR 2026-11-23 R14 Bölge Tepkisi). It does **not** mean every mine was found or the land is safe/cleared. The result reports requested, reachable, validly scanned, degraded, unknown and unreachable areas plus anomaly count and configuration revision.

## Route Output

The current candidate route is `/navigation/survey_route` (`nav_msgs/msg/Path`) and the Gateway publishes the bounded JSON equivalent. It is a navigation proposal constrained by known traversability/keep-outs; it is not a public safe-route certification.

## Failure Conditions

Localization/TF loss, stale detector reading, invalid detector health, map discontinuity, no permissible route, command safety failure, E-stop or operator stop all generate an explicit status. Physical mode additionally remains blocked by existing vehicle freshness/E-stop gates.
