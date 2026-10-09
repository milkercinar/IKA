# Tuna Çakar — Advisor Review Onboarding

Read `PROJECT_STATUS.md`, `DECISIONS.md`, canonical System Architecture/Interface v1, experiment standard and the latest role `STATUS.md`/`HANDOFF.md` files.

Advisor feedback should distinguish requirement, recommendation and open question. A recommendation does not silently change frozen scope, versions or contracts; the team records an accepted change through ADR.

For reviews, cite the relevant experiment IDs, Git commit/config and whether evidence came from Fake, Gazebo, bench or physical rover. Record accepted decisions in `DECISIONS.md`, requested cross-team actions in `_shared/HANDOFF.md`, and high-level project impact in `PROJECT_STATUS.md`.

Repository review records are prepared on a `feature/shared-*` branch and become team-visible after merge/push to `origin/develop`. Advisor review does not directly update `main`; the authorized release coordinator promotes an accepted `develop` candidate.
