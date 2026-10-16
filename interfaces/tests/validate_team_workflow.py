#!/usr/bin/env python3
"""Fail CI when the shared develop/main or portable-dev rules drift."""

import json
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]

ROLE_DOCS = [
    ROOT / "docs" / "01_team" / "ONBOARDING_OGUZHAN.md",
    ROOT / "docs" / "01_team" / "ONBOARDING_AI_PERCEPTION.md",
    ROOT / "docs" / "01_team" / "ONBOARDING_ZEYNEP.md",
    ROOT / "docs" / "01_team" / "ONBOARDING_MECHANICAL.md",
    ROOT / "docs" / "01_team" / "ONBOARDING_ELECTRICAL_ELECTRONICS.md",
    ROOT / "docs" / "01_team" / "ONBOARDING_ADVISOR.md",
    ROOT / "workspaces" / "rover_core" / "CONTRACT_USAGE.md",
    ROOT / "workspaces" / "ai_perception" / "CONTRACT_USAGE.md",
    ROOT / "workspaces" / "ground_station" / "CONTRACT_USAGE.md",
    ROOT / "workspaces" / "mechanical" / "CONTRACT_USAGE.md",
    ROOT / "workspaces" / "electrical_electronics" / "CONTRACT_USAGE.md",
    ROOT / "workspaces" / "_shared" / "CONTRACT_USAGE.md",
    ROOT / "workspaces" / "_unassigned" / "CONTRACT_USAGE.md",
]

PERSONAL_DOC_REQUIREMENTS = {
    ROOT / "docs" / "01_team" / "ONBOARDING_OGUZHAN.md": [
        "people/oguzhan_elmas/AI_WORKLOG.md"
    ],
    ROOT / "docs" / "01_team" / "ONBOARDING_AI_PERCEPTION.md": [
        "people/mustafa_ilker_cinar/AI_WORKLOG.md",
        "people/baran_azabagaoglu/AI_WORKLOG.md",
    ],
    ROOT / "docs" / "01_team" / "ONBOARDING_ZEYNEP.md": [
        "people/zeynep_cakir/AI_WORKLOG.md",
    ],
    ROOT / "docs" / "01_team" / "ONBOARDING_ELECTRICAL_ELECTRONICS.md": [
        "people/nisa_koyak/AI_WORKLOG.md",
    ],
    ROOT / "docs" / "01_team" / "ONBOARDING_MECHANICAL.md": [
        "people/ahmet_bagci/AI_WORKLOG.md",
        "people/sumeyye/AI_WORKLOG.md",
    ],
    ROOT / "docs" / "01_team" / "ONBOARDING_ADVISOR.md": [
        "people/tuna_cakar/AI_WORKLOG.md"
    ],
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    workflow = (ROOT / "docs" / "04_software" / "GIT_WORKFLOW.md").read_text(
        encoding="utf-8"
    )
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    context = (ROOT / "AI_CONTEXT.md").read_text(encoding="utf-8")
    agent_guide = (ROOT / "AI_AGENT_GUIDE.md").read_text(encoding="utf-8")
    ai_instructions = (ROOT / "AI_INSTRUCTIONS.md").read_text(encoding="utf-8")
    sync_script = (ROOT / "scripts" / "sync_develop.sh").read_text(encoding="utf-8")
    people = yaml.safe_load(
        (ROOT / "people" / "registry.yaml").read_text(encoding="utf-8")
    )["people"]
    runtime_profiles = yaml.safe_load(
        (ROOT / "compatibility" / "runtime_profiles.yaml").read_text(encoding="utf-8")
    )["profiles"]

    expected_role_map = {
        "mustafa_ilker_cinar": ("ai_perception", "workspaces/ai_perception"),
        "baran_azabagaoglu": ("ai_perception", "workspaces/ai_perception"),
        "zeynep_cakir": ("ground_station", "workspaces/ground_station"),
        "nisa_koyak": ("electrical_electronics_owner", "workspaces/electrical_electronics"),
    }
    for person_id, (role, workspace) in expected_role_map.items():
        require(person_id in people, f"missing active role owner: {person_id}")
        require(people[person_id]["role"] == role, f"role drift: {person_id}")
        require(
            people[person_id]["technical_workspaces"] == [workspace],
            f"workspace drift: {person_id}",
        )

    for profile, role in {
        "ilker": "ai_perception",
        "zeynep": "ground_station",
        "baran": "ai_perception",
    }.items():
        require(profile in runtime_profiles, f"missing runtime profile: {profile}")
        require(runtime_profiles[profile]["role"] == role, f"runtime role drift: {profile}")

    for document in ROLE_DOCS:
        text = document.read_text(encoding="utf-8")
        require(
            "origin/develop" in text and "main" in text,
            f"role Git delivery rule missing: {document.relative_to(ROOT)}",
        )
        require(
            "AI_WORKLOG" in text or "person log" in text,
            f"role personal-history rule missing: {document.relative_to(ROOT)}",
        )

    for document, required_paths in PERSONAL_DOC_REQUIREMENTS.items():
        text = document.read_text(encoding="utf-8")
        for required_path in required_paths:
            require(
                required_path in text,
                f"role must name exact personal log {required_path}: "
                f"{document.relative_to(ROOT)}",
            )

    for name, text in {
        "AGENTS.md": agents,
        "AI_CONTEXT.md": context,
        "AI_AGENT_GUIDE.md": agent_guide,
        "AI_INSTRUCTIONS.md": ai_instructions,
        "GIT_WORKFLOW.md": workflow,
    }.items():
        require("origin/develop" in text, f"{name} must name the shared remote baseline")
        require(
            "scripts/sync_develop.sh" in text,
            f"{name} must direct clean sessions to the safe sync helper",
        )
        require(
            "people/registry.yaml" in text and "AI_WORKLOG.md" in text,
            f"{name} must require person resolution and personal AI history",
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

    setup_doc = (ROOT / "docs" / "04_software" / "TEAM_MACHINE_SETUP.md").read_text(
        encoding="utf-8"
    )
    # Only executed lines matter; hint messages may name the commands to run.
    preflight = "\n".join(
        line
        for line in (ROOT / "scripts" / "check_dev_setup.sh")
        .read_text(encoding="utf-8")
        .splitlines()
        if not line.strip().startswith(("#", "echo ", "pass ", "warn ", "fail "))
    )
    for name, text in {
        "AGENTS.md": agents,
        "AI_CONTEXT.md": context,
        "GIT_WORKFLOW.md": workflow,
        "TEAM_MACHINE_SETUP.md": setup_doc,
    }.items():
        require(
            "scripts/check_dev_setup.sh" in text,
            f"{name} must start sessions with the read-only preflight",
        )
    for name, text in {"AGENTS.md": agents, "GIT_WORKFLOW.md": workflow}.items():
        require(
            "TEAM_MACHINE_SETUP.md" in text,
            f"{name} must link the team machine setup guide",
        )
    for fragment in ("--base develop", "LOCAL_ONLY_NOT_SHARED", "AI Kontrol Listesi"):
        require(fragment in setup_doc, f"team setup guide missing: {fragment}")
    for forbidden in (
        "git push",
        "git reset",
        "git switch",
        "git checkout",
        "git commit",
        "git branch -D",
        "git branch -d",
        "rm -",
    ):
        require(
            forbidden not in preflight,
            f"check_dev_setup.sh must stay read-only; found: {forbidden}",
        )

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
