# AI_INSTRUCTIONS.md

Start a clean new task with `bash scripts/sync_develop.sh` so the baseline is `origin/develop`; preserve dirty/active work rather than switching blindly. Read [AGENTS.md](AGENTS.md), [AI_CONTEXT.md](AI_CONTEXT.md) and [CURRENT_HARDWARE_STATE.md](docs/03_hardware/CURRENT_HARDWARE_STATE.md) first. Current state is simulation-only with no physical project hardware; requirements lists are not inventory. Resolve the actual human owner with `people/registry.yaml`, then read that person's `PROFILE.md` and newest `AI_WORKLOG.md` entry. Continue with Project Status, canonical System Architecture, canonical Interface v1, the person's role onboarding document and the relevant workspace records.

Do not invent versions, topic/frame/schema names, hardware values or calibration. Architecture Freeze v0.1 and Fake/Gazebo/Physical parity apply to every task.

Before ending every task, update both technical workspace memory and the actual human owner's `people/<person_id>/AI_WORKLOG.md` with the detailed newest-first template. Separate the active AI as performer from the human owner, include files, tests/not-run tests, decisions, Git delivery, risks and next step. If owner identity is unknown, use `_unassigned`; never guess. Completed shared work must reach `origin/develop`; `main` remains release-only.
