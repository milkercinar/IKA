#!/usr/bin/env python3
"""Resolve a team-member alias and print their latest or complete AI worklog."""

import argparse
from pathlib import Path
import re
import sys

import yaml


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "people" / "registry.yaml"
MARKER_PATTERN = re.compile(r"<!--\s*AI_WORKLOG_ENTRIES_START\s*-->")


def normalize(value: str) -> str:
    return " ".join(value.casefold().strip().split())


def resolve_person(query: str, registry: dict) -> tuple[str, dict]:
    wanted = normalize(query)
    matches = []
    for person_id, person in registry["people"].items():
        candidates = [person_id, person["display_name"], *person["aliases"]]
        if wanted in {normalize(str(candidate)) for candidate in candidates}:
            matches.append((person_id, person))
    if len(matches) != 1:
        available = ", ".join(
            person["display_name"] for person in registry["people"].values()
        )
        raise ValueError(
            f"Expected one person for {query!r}, found {len(matches)}. "
            f"Known people: {available}"
        )
    return matches[0]


def latest_entry(worklog: str) -> str:
    parts = MARKER_PATTERN.split(worklog, maxsplit=1)
    if len(parts) != 2:
        raise ValueError("AI worklog marker is missing")
    body = parts[1].strip()
    if body.startswith("_NO_ACTIVITY_RECORDED"):
        return body
    heading = re.search(r"^##\s+", body, flags=re.MULTILINE)
    if not heading:
        raise ValueError("No activity sentinel or structured entry found")
    start = heading.start()
    next_heading = re.search(r"^##\s+", body[heading.end() :], flags=re.MULTILINE)
    end = heading.end() + next_heading.start() if next_heading else len(body)
    return body[start:end].rstrip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("person", help="person ID, display name or registered alias")
    parser.add_argument(
        "--all",
        action="store_true",
        help="print the complete personal worklog instead of the latest entry",
    )
    args = parser.parse_args()

    registry = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))
    try:
        person_id, person = resolve_person(args.person, registry)
        log_path = ROOT / person["ai_worklog"]
        worklog = log_path.read_text(encoding="utf-8")
        output = worklog if args.all else latest_entry(worklog)
    except (KeyError, OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    print(f"Person: {person['display_name']} ({person_id})")
    print(f"Worklog: {log_path.relative_to(ROOT)}")
    print()
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
