# rover_survey

SurveyArea orchestrator (MVP R13, simulation-first; ADR 2026-11-11 "R13 dilim 1").

- Action server `survey_area` (`rover_interfaces/action/SurveyArea`; name follows the Nav2 convention of the registered type, like `navigate_to_pose`). Goal: local-map polygon in `map`; WGS84/global survey is rejected.
- Polygon validation: simple (non-self-intersecting, no repeated vertex), finite, area within policy limits.
- Boustrophedon lanes parallel to the longest edge, spaced detector swath × (1 − overlap); base_link targets shifted by the detector offset so the detector reaches the lane edges. Lanes run through Nav2 NavigateToPose, i.e. the canonical safe command chain and the `rover_vehicle` gates.
- Obstacle-aware lanes (R13 slice 2): just before a lane is driven it is split at lethal `/mapping/traversability` cells; the navigation footprint (`sandbox_dimensions.yaml`) plus `lanes.obstacle_clearance_m` must stay off every lethal cell. The lane start up to the first obstacle keeps the planned heading, the far side is driven from the other lane end towards the obstacle, so the detector reaches both sides. Both piece ends must leave room to turn in place (footprint turn radius + clearance + `lanes.goal_tolerance_margin_m`, the Nav2 xy goal tolerance); pieces are trimmed inwards to such ends, so a band around obstacles can stay unknown (EXP_SURVEY_002). A changed split republishes the route (new revision).
- Goal monitoring (policy `navigation`, simulation time): a lane goal that exceeds its timeout or makes no progress (straight-line or Nav2 path distance) within the stuck window is cancelled and its surroundings become unreachable; the survey continues and ends `partial` instead of looping in Nav2 recovery.
- Evidence (`/mapping/survey_state`, `SurveyGrid`): a detector sample marks its swath disc `scanned_no_indication` only if health OK, quality, reading age, detector map pose, speed and detector height (map pose of `ground_detector_link` vs the track contact plane) all pass the policy; failed samples can only turn unknown cells into `degraded_scan`; a valid sample at/above the indication threshold marks `suspected_hazard`. `scanned_no_indication` is never safe/cleared.
- Status (`/mission/survey_status`), route (`/navigation/survey_route`, candidate route only), result: requested / reachable / valid-scanned / degraded / unknown / unreachable areas, suspected clusters, `completed` (all reachable cells visited under policy) or `partial`.
- Policy: `config/survey_simulation.yaml` (`survey-policy-v0.1`, all placeholders).

Not yet (R13 slice 2 rest, R14): pivot/reverse sweep policy at lane ends, hazard keep-out and replanning, map save/restore per mission.
