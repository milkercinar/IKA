#!/usr/bin/env python3
"""Fail CI when the shared develop/main or portable-dev rules drift."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

ROLE_DOCS = [
    ROOT / "docs" / "01_team" / "ONBOARDING_OGUZHAN.md",
    ROOT / "docs" / "01_team" / "ONBOARDING_AI_PERCEPTION.md",
    ROOT / "docs" / "01_team" / "ONBOARDING_ZEYNEP.md",
    ROOT / "docs" / "01_team" / "ONBOARDING_MECHANICAL.md",
    ROOT / "docs" / "01_team" / "ONBOARDING_ADVISOR.md",
    ROOT / "workspaces" / "rover_core" / "CONTRACT_USAGE.md",
    ROOT / "workspaces" / "ai_perception" / "CONTRACT_USAGE.md",
    ROOT / "workspaces" / "ground_station" / "CONTRACT_USAGE.md",
    ROOT / "workspaces" / "mechanical" / "CONTRACT_USAGE.md",
    ROOT / "workspaces" / "_shared" / "CONTRACT_USAGE.md",
    ROOT / "workspaces" / "_unassigned" / "CONTRACT_USAGE.md",
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    workflow = (ROOT / "docs" / "04_software" / "GIT_WORKFLOW.md").read_text(
        encoding="utf-8"
    )
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    context = (ROOT / "AI_CONTEXT.md").read_text(encoding="utf-8")
    sync_script = (ROOT / "scripts" / "sync_develop.sh").read_text(encoding="utf-8")

    for document in ROLE_DOCS:
        text = document.read_text(encoding="utf-8")
        require(
            "origin/develop" in text and "main" in text,
            f"role Git delivery rule missing: {document.relative_to(ROOT)}",
        )

    for name, text in {
        "AGENTS.md": agents,
        "AI_CONTEXT.md": context,
        "GIT_WORKFLOW.md": workflow,
    }.items():
        require("origin/develop" in text, f"{name} must name the shared remote baseline")
        require(
            "scripts/sync_develop.sh" in text,
            f"{name} must direct clean sessions to the safe sync helper",
        )

    require(
        "release" in workflow.lower()
        and "Direct feature pushes to `main` are prohibited" in workflow,
        "main release-only policy drift",
    )
    for fragment in (
        "git status --porcelain",
        "git fetch --prune origin",
        "git switch develop",
        "git pull --ff-only origin develop",
    ):
        require(fragment in sync_script, f"safe develop sync guard missing: {fragment}")

    for relative_path in (
        ".devcontainer/devcontainer.json",
        ".devcontainer/ai-perception/devcontainer.json",
    ):
        config = json.loads((ROOT / relative_path).read_text(encoding="utf-8"))
        require(
            config.get("hostRequirements", {}).get("gpu") == "optional",
            f"portable optional-GPU policy drift: {relative_path}",
        )

    print(
        "validated shared origin/develop delivery, release-only main, safe sync "
        f"and optional GPU policy across {len(ROLE_DOCS)} role documents"
    )


if __name__ == "__main__":
    main()
