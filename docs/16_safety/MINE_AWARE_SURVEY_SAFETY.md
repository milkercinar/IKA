# Mine-Aware Survey Safety Boundary

Status: mandatory for every detector/survey task.

## Prohibited Claims and Tests

- No student-led test with explosive, live mine or suspected ordnance.
- No “safe”, “cleared”, “mine-free” or “all mines found” claim from no-signal data or rover traversal.
- No marketing/operational claim that the current prototype is a certified mine detector or demining system.
- No route presented as safe for people merely because the rover traversed it.

## Allowed Current Work

Simulation, recorded/synthetic signals, ordinary inert targets, laboratory fixtures and controlled non-hazardous test grounds. Any future real suspected area requires competent authority, qualified organization, legal permissions, site-specific risk assessment and separate approved SOP; repository architecture alone is not authorization.

## Autonomous Behavior

Per-event operator approval is not required in the project mission logic. When a valid indication occurs, the system records evidence, expands an uncertainty-aware exclusion zone, replans around it and continues reachable coverage. It stops/fails or marks partial when detector/localization/safety health is invalid, when the only path violates an exclusion/unknown-ground policy, or when any E-stop/operator stop is active.

The no-audible-alarm requirement affects presentation only; software event, health and audit recording remain mandatory.

## Field Controls

For inert tests: site controller, exclusion boundary, E-stop operator, low-speed limit, predeclared test objects, target inventory recovery, weather/soil log, start/end count, emergency route and post-test inspection. Exact limits wait for accepted hardware/risk review.

Reference framework: [IMAS 08.20 Technical Survey](https://www.mineactionstandards.org/standards/08-20/), [IMAS 07.11 Land Release](https://www.mineactionstandards.org/standards/07-11/), [IMAS 05.10 Information Management](https://www.mineactionstandards.org/standards/05-10/), [IMAS 08.40 Marking explosive ordnance hazards](https://www.mineactionstandards.org/standards/08-40/) and [IMAS 03.40 Equipment Test and Evaluation](https://www.mineactionstandards.org/standards/03-40/).
