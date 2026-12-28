# Sim release checklist harness (SIMULATION_ONLY)

Until 2026-12-28 these scripts lived outside the repository (`~/ika_r18_runs/v11/run.sh`, `v05/outage_harness.sh`,
`auto1209/`, `nav068/`, `nat010/tools/`). They are copied here unchanged in behaviour; only paths are derived from
the checkout the script lives in, so any worktree can run them.

| File | Role |
| --- | --- |
| `run_release.sh OUT [STAGES]` | Builds this checkout, runs stages 1–6 (see header). Same commands as EXP_RELEASE_013. |
| `outage_harness.sh` | Broker outage helper for `test_sim_gateway_reconnect` (stages 1–3). |
| `start_auto.sh DIR` / `stop_auto.sh DIR` | Plateau-world stack for the mission battery (stage 5). |
| `battery.py`, `ramp.py` | Battery E (B1–B7 + home) and ramp R missions through the ground station API. |
| `drift_log3.py` | Localization error log during battery runs (L1). |
| `eval_bat.py OUT` | G1–G4 / L1 evaluation of stage 5 (EXP_NAV_066 rules). |
| `ditch_envelope.sh OUT/s3` | Ditch envelope rule (7.2 ≤ x−137 ≤ 8.1, \|y−44\| ≤ 0.45). Never judge ditch by the test exit code. |

Criteria are pre-registered in `workspaces/rover_core/experiments/EXP_RELEASE_*.md`, never in these scripts.
One Gazebo at a time; `ROS_LOCALHOST_ONLY=1` is set by the runner. Ground station deps (`.venv`) default to the
same checkout (`GSW` overrides).
