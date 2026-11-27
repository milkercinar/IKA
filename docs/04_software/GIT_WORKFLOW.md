# Git Integration and Release Workflow

Status: Canonical team workflow. Applies to every person and every AI-assisted session.

Role owners may complete and merge their own CI-green feature PRs into `develop` without Oğuzhan's personal approval. The standing authority and limits are in [DECISION_AUTHORITY.md](../01_team/DECISION_AUTHORITY.md); GitHub repository access and required CI still apply.

Machine setup, per-session commands, delivery commands and the AI checklist are in [TEAM_MACHINE_SETUP.md](TEAM_MACHINE_SETUP.md). Run the read-only preflight `bash scripts/check_dev_setup.sh` at the start of every session.

## Branch Roles

| Branch | Purpose | Allowed content |
| --- | --- | --- |
| `feature/<area>-<task>` | One owned task | Work in progress; may temporarily fail |
| `develop` | Shared integration and the next team baseline | Completed feature work whose relevant checks pass; may still contain integrated work awaiting full release acceptance |
| `main` | Demonstrable, working release baseline | Only a version promoted from `develop` after the release checklist passes |

No feature work starts directly on `main` or `develop`. Historical commits are not rewritten, but this rule applies to all new work.

## What “Other AI Chats Can See It” Means

A local commit is visible only on that computer. Pushing only a feature branch also does not update the team baseline. Work becomes the common AI/team baseline only after it is merged into `develop` and `origin/develop` is updated.

Every new AI chat/session must first run the read-only preflight, then begin from a clean worktree and load the remote integration baseline:

```bash
bash scripts/check_dev_setup.sh
bash scripts/sync_develop.sh
```

`check_dev_setup.sh` verifies the `origin` remote, Git identity, GitHub reachability, local `develop` tracking/currency, current branch/worktree state, the personal `.env` profile and optional `gh` login. Any `FAIL` blocks the session until fixed.

The script refuses a dirty worktree, fetches `origin`, switches to `develop` and performs only a fast-forward pull. It never deletes branches, commits or files. If a task is already active on a feature branch, do not run the script blindly; inspect `git status`, the relevant `ACTIVE_TASK.md` and the feature branch first.

After syncing, the AI reads `AI_CONTEXT.md`, `AGENTS.md`, `PROJECT_STATUS.md`, this document, the role onboarding and workspace records. Repository files do not appear in another chat magically: that chat must have GitHub access and must fetch/pull `origin/develop`.

## Task Flow

1. Confirm a clean/safely understood worktree and inspect all `workspaces/*/ACTIVE_TASK.md` files.
2. Synchronize local `develop` with `origin/develop` using `scripts/sync_develop.sh`.
3. Create a task branch from that exact commit, for example `feature/ground-station-fake-rover`.
4. Resolve the actual human owner in `people/registry.yaml`; read their `PROFILE.md`/`AI_WORKLOG.md` and open the role/shared `ACTIVE_TASK.md` before editing common files.
5. Implement and test. Update technical status/worklog/handoff records and add the detailed newest-first entry to each actual human owner's `people/<person_id>/AI_WORKLOG.md`.
6. Fetch `origin` again before integration. Rebase or merge the latest `origin/develop` into the feature branch without rewriting another person's published work.
7. Run all relevant checks. Commit and push the feature branch for review/backup.
8. Open a pull request into `develop` and merge it after `validate` is green; this is the default for every member. Oğuzhan may instead fast-forward `develop` to the already CI-green feature commit.
9. Verify the integrated commit is on `origin/develop` (`git branch -r --contains <commit>`).
10. Record the integrated commit ID and actual tests in both the technical workspace worklog and the personal AI worklog.
11. Delete the merged feature branch locally and on GitHub (`gh pr merge --delete-branch`, or `git push origin --delete <branch>` after a fast-forward integration). Merged branches are not kept as parallel sources of truth.

An AI must not claim a task is shared or finished while its required commits exist only locally. If network/authentication is unavailable, record `LOCAL_ONLY_NOT_SHARED` in `ACTIVE_TASK.md`/`HANDOFF.md` and give the exact branch/commit that still needs pushing.

## Promotion to main

`main` is not the daily integration branch. Only Oğuzhan or an explicitly named release coordinator promotes `develop` to `main`, by fast-forward pushing an already CI-green `develop` commit so both branches keep the same commit IDs (see Verified GitHub State). Since 2026-11-25 Oğuzhan has authorised ekip to perform the promotion (fast-forward and release tag) on his behalf once the release's checklist has passed; the decision of which commit becomes a release stays his (ADR 2026-11-25 "Simülasyon Sürümleri"). A promotion requires:

- `develop` is synchronized and the worktree is clean;
- contract/schema/repository/profile/Compose checks pass;
- all tests relevant to the release scope pass in the frozen Jammy/Humble environment;
- Fake/Gazebo/Physical claims match evidence actually collected;
- open blockers and TBDs are explicit in `PROJECT_STATUS.md`;
- role/shared worklogs and handoffs identify the candidate commit;
- no secret, local `.env`, generated build output or unreviewed binary is included.

For rover releases, a static graph test alone is insufficient. The canonical simulation smoke and scenario-level acceptance required by that release must pass. Until the digital twin exists, `main` can contain a documentation/platform release but must not be described as a working rover release.

Direct feature pushes to `main` are prohibited. A failed release candidate remains on `develop`, is fixed through a new feature branch and is never force-promoted.

Model-file pre-releases (`ai-models-*`, ADR 2026-11-24 "R11/R15 Algılama") are not promotions. A GitHub pre-release whose tag points at a `develop` commit containing the matching model cards may carry only the ONNX files the cards name (sha256-checked by `ai/tools/fetch_models.sh`); it is titled as model files, not as a software release, never moves `main` and is never presented as a rover release. The model owner (AI/Perception) uploads it.

## GitHub Protection Target

Repository administrators should protect `main` with:

- pull requests required before merge;
- the `Contract and repository checks / validate` status check required;
- force pushes and deletions disabled;
- conversation resolution required;
- administrator bypass used only for the release promotion below or repository recovery.

`develop` should require the same CI check before merge while still allowing normal integration PRs. Protection settings are external GitHub state; their actual enabled/disabled status must be checked rather than inferred from this document.

### Verified GitHub State (2026-10-09)

Rechecked 2026-11-07 via GitHub API: `main` still requires **0** approving reviews; `develop` has no required PR review rule and still requires `validate`. GitHub is not asking for Oğuzhan's personal review to deliver a role PR to `develop`.

Read back through the GitHub API after Oğuzhan applied the settings:

| Setting | `main` | `develop` |
| --- | --- | --- |
| Required status check | `validate` (GitHub Actions), branch must be up to date | `validate` (GitHub Actions), up-to-date not required |
| Pull request required | Yes, 0 approvals | No |
| Conversation resolution | Required | Not required |
| Force push / deletion | Blocked | Blocked |
| Enforce for administrators | No | No |

Repository default branch is `develop`, so new clones and new pull requests start from the integration baseline.

Consequences for daily work:

- `develop` accepts a push only when that exact commit already passed `validate`. Push the feature branch first, wait for green CI, then fast-forward `develop` to the same commit; otherwise open a pull request into `develop`.
- Release promotion is Oğuzhan's fast-forward push of an already CI-green `develop` commit to `main`, so `main` and `develop` keep the same commit IDs. GitHub reports this as an administrator bypass of the pull-request rule; that bypass is reserved for this promotion and repository recovery. Other members reach `main` only through a pull request.
- The repository is owned by a personal account, so GitHub cannot restrict `main` pushes to named people; release-only `main` is enforced by the pull-request rule plus this policy.
