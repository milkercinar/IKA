#!/usr/bin/env python3
"""Validate active structured files and local Markdown links without mutation."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

import yaml


ROOT = Path(__file__).resolve().parents[2]
LINK_PATTERN = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
EXTERNAL_PREFIXES = (
    "http://",
    "https://",
    "mailto:",
    "ai-conversation://",
    "agent://",
    "data:",
    "tel:",
)


# colcon output of an in-tree (native, ADR 2026-12-02) build: generated and git-ignored.
COLCON_OUTPUT = ("ros2_ws/build/", "ros2_ws/install/", "ros2_ws/log/")


def active(path: Path) -> bool:
    relative = path.relative_to(ROOT).as_posix()
    return (
        ".git" not in path.parts
        and "node_modules" not in path.parts  # npm install output (git-ignored), e.g. ground_station/frontend
        and not relative.startswith("docs/99_archive/")
        and not relative.startswith(COLCON_OUTPUT)
    )


def validate_structured_files() -> tuple[int, int, int]:
    json_files = [path for path in ROOT.rglob("*.json") if active(path)]
    yaml_files = [
        path
        for pattern in ("*.yaml", "*.yml")
        for path in ROOT.rglob(pattern)
        if active(path)
    ]
    xml_files = list(
        dict.fromkeys(
            [path for path in ROOT.rglob("*.xml") if active(path)]
            + [path for path in ROOT.rglob("package.xml") if active(path)]
        )
    )

    for path in json_files:
        json.loads(path.read_text(encoding="utf-8"))
    for path in yaml_files:
        yaml.safe_load(path.read_text(encoding="utf-8"))
    for path in xml_files:
        ET.parse(path)

    return len(json_files), len(yaml_files), len(xml_files)


def validate_markdown_links() -> tuple[int, int]:
    markdown_files = [path for path in ROOT.rglob("*.md") if active(path)]
    checked = 0
    missing: list[str] = []

    for document in markdown_files:
        for raw_target in LINK_PATTERN.findall(document.read_text(encoding="utf-8")):
            target = raw_target.strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            target = target.split("#", 1)[0]
            if not target or target.startswith(EXTERNAL_PREFIXES):
                continue

            decoded = unquote(target)
            candidate = Path(decoded) if decoded.startswith("/") else document.parent / decoded
            checked += 1
            if not candidate.exists():
                missing.append(f"{document.relative_to(ROOT)} -> {raw_target}")

    if missing:
        raise ValueError("Broken local Markdown links:\n" + "\n".join(missing))
    return len(markdown_files), checked


def main() -> int:
    try:
        json_count, yaml_count, xml_count = validate_structured_files()
        markdown_count, link_count = validate_markdown_links()
    except Exception as error:  # validation CLI should print one actionable failure
        print(error, file=sys.stderr)
        return 1

    print(
        "validated "
        f"{json_count} JSON, {yaml_count} YAML, {xml_count} XML; "
        f"{link_count} local links in {markdown_count} active Markdown files"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
