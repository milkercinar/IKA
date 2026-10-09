#!/usr/bin/env python3
"""Validate per-person AI history structure and optional PR update evidence."""

import argparse
from pathlib import Path
import subprocess
import sys

import yaml


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from mvp_plan import check_plan, parse_plan  # noqa: E402
REGISTRY_PATH = ROOT / "people" / "registry.yaml"
MARKER = "<!-- AI_WORKLOG_ENTRIES_START -->"
NO_ACTIVITY = "_NO_ACTIVITY_RECORDED:"
ENTRY_LABELS = [
    "- Kayıt durumu:",
    "- İnsan sahibi:",
    "- İşi yapan:",
    "- Kişinin bu görevdeki rolü:",
    "- İstek ve kapsam:",
    "- Başlangıç durumu:",
    "- Ayrıntılı yapılanlar:",
    "- Değiştirilen/oluşturulan dosyalar:",
    "- Kararlar ve contract etkisi:",
    "- Doğrulama:",
    "- Çalıştırılmayanlar:",
    "- Git teslimi:",
    "- Handoff ve bağımlılıklar:",
    "- Açık riskler ve TBD:",
    "- Sonraki adım:",
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def validate_registry() -> int:
    registry = yaml.safe_load(REGISTRY_PATH.read_text(encoding="utf-8"))
    require(registry["schema_version"] == "1.0", "person registry version drift")
    require(
        registry["log_policy"] == "newest_first_after_marker",
        "personal log ordering policy drift",
    )
    require(registry["marker"] == "AI_WORKLOG_ENTRIES_START", "marker drift")

    people = registry["people"]
    require(len(people) >= 8, "all named team members plus _unassigned are required")
    aliases: dict[str, str] = {}

    for person_id, person in people.items():
        profile_path = ROOT / person["profile"]
        worklog_path = ROOT / person["ai_worklog"]
        require(profile_path.is_file(), f"missing profile for {person_id}")
        require(worklog_path.is_file(), f"missing AI worklog for {person_id}")
        require(
            person["profile"].startswith(f"people/{person_id}/"),
            f"profile path/person ID mismatch: {person_id}",
        )
        require(
            person["ai_worklog"].startswith(f"people/{person_id}/"),
            f"worklog path/person ID mismatch: {person_id}",
        )

        profile = profile_path.read_text(encoding="utf-8")
        worklog = worklog_path.read_text(encoding="utf-8")
        require(f"Person ID: `{person_id}`" in profile, f"profile ID drift: {person_id}")
        if person.get("mvp_plan"):
            plan_path = ROOT / person["mvp_plan"]
            require(
                person["mvp_plan"].startswith(f"people/{person_id}/"),
                f"MVP plan path/person ID mismatch: {person_id}",
            )
            require(plan_path.is_file(), f"missing MVP plan for {person_id}")
            try:
                check_plan(parse_plan(plan_path.read_text(encoding="utf-8")))
            except ValueError as error:
                raise AssertionError(f"{person_id} MVP plan: {error}") from error
            require(
                "MVP_PLAN.md" in profile,
                f"profile must link the MVP plan: {person_id}",
            )
        require(worklog.count(MARKER) == 1, f"worklog marker drift: {person_id}")

        body = worklog.split(MARKER, maxsplit=1)[1].strip()
        has_no_activity = body.startswith(NO_ACTIVITY)
        has_entry = body.startswith("## ")
        require(
            has_no_activity or has_entry,
            f"worklog must start with latest entry or sentinel: {person_id}",
        )
        if has_entry:
            first_entry = body.split("\n## ", maxsplit=1)[0]
            for label in ENTRY_LABELS:
                require(label in first_entry, f"{person_id} latest entry missing {label}")

        candidates = [person_id, person["display_name"], *person["aliases"]]
        for candidate in candidates:
            normalized = " ".join(str(candidate).casefold().strip().split())
            previous = aliases.get(normalized)
            require(
                previous in (None, person_id),
                f"ambiguous person alias {candidate!r}: {previous} vs {person_id}",
            )
            aliases[normalized] = person_id

    return len(people)


def validate_pr_changed_log(base_ref: str) -> None:
    result = subprocess.run(
        ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    changed = set(result.stdout.splitlines())
    changed_person_logs = [
        path
        for path in changed
        if path.startswith("people/") and path.endswith("/AI_WORKLOG.md")
    ]
    require(
        bool(changed_person_logs),
        "every PR must update at least one people/<person_id>/AI_WORKLOG.md",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-changed-since")
    args = parser.parse_args()

    count = validate_registry()
    if args.require_changed_since:
        validate_pr_changed_log(args.require_changed_since)
    print(f"validated {count} personal AI history profiles/worklogs")


if __name__ == "__main__":
    main()
