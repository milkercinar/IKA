## Target

- [ ] This PR targets `develop` for normal integration.
- [ ] If it targets `main`, it is an explicitly authorized release promotion from `develop`.

## Contract and scope

- [ ] I read `AI_CONTEXT.md`, `AGENTS.md` and the role `CONTRACT_USAGE.md`.
- [ ] No frozen topic/frame/schema/version was invented or changed without ADR and synchronized contract files.
- [ ] Fake/Gazebo/Physical parity is preserved where applicable.
- [ ] Unknown hardware/calibration/safety values remain `TBD`.

## Evidence

- [ ] Relevant automated checks passed; exact commands/results are recorded below.
- [ ] Workspace `ACTIVE_TASK`, `STATUS`, `WORKLOG` and applicable `HANDOFF` are updated.
- [ ] Every actual human owner has a detailed newest-first `people/<person_id>/AI_WORKLOG.md` entry with the same task ID.
- [ ] No secret, local `.env`, generated build output or unrelated user change is included.

Tests and evidence:

```text
TBD
```

## main release promotion only

- [ ] Candidate is the current accepted `develop` commit.
- [ ] Release-scope integration/acceptance tests passed in the frozen target environment.
- [ ] `PROJECT_STATUS.md` states remaining blockers/TBDs without overstating hardware or rover readiness.
