# Tuna Çakar — Advisor Review Onboarding

Read `PROJECT_STATUS.md`, `DECISIONS.md`, `docs/03_hardware/CURRENT_HARDWARE_STATE.md`, canonical System Architecture/Interface v1, mine-aware scope/role/safety/research documents, experiment standard, `people/registry.yaml`, `people/tuna_cakar/PROFILE.md`, the newest `people/tuna_cakar/AI_WORKLOG.md` entry and the latest role `STATUS.md`/`HANDOFF.md` files. Current evidence mode is simulation-only; advisor summaries must not describe future hardware categories as selected, ordered or physically present.

Advisor feedback should distinguish requirement, recommendation and open question. A recommendation does not silently change frozen scope, versions or contracts; the team records an accepted change through ADR.

For mine-aware work, review the research question, IMAS-aligned terminology, legal/ethical boundary, experiment validity and publication claims. Require a strict separation between detector indication, suspected hazard, confirmed hazard and authority-confirmed clear land; the student prototype never self-certifies clearance.

For reviews, cite the relevant experiment IDs, Git commit/config and whether evidence came from Fake, Gazebo, bench or physical rover. Record accepted decisions in `DECISIONS.md`, requested cross-team actions in `_shared/HANDOFF.md`, and high-level project impact in `PROJECT_STATUS.md`.

Repository review records are prepared on a `feature/shared-*` branch and become team-visible after merge/push to `origin/develop`. Advisor review does not directly update `main`; the authorized release coordinator promotes an accepted `develop` candidate.

Before the AI chat ends, update the relevant shared decision/handoff records and prepend a detailed entry to `people/tuna_cakar/AI_WORKLOG.md`. Separate the AI tool from Tuna Çakar as the human review owner; include reviewed evidence, files/decisions affected, validations performed or not performed, Git delivery, open questions and the next requested review/action.
