"""Parse and check a person's MVP_PLAN.md (shared by the CLI and CI validator)."""

from __future__ import annotations

from dataclasses import dataclass
import re

STATUSES = {"DONE", "IN_PROGRESS", "NEXT", "TODO", "BLOCKED", "GATED"}
CURRENT_PATTERN = re.compile(r"^Current MVP:\s*(\S+)\s*$", re.MULTILINE)
ROW_PATTERN = re.compile(
    r"^\|\s*([A-Z]\d+)\s*\|\s*(.+?)\s*\|\s*([A-Z_]+)\s*\|", re.MULTILINE
)
ID_ROW_PATTERN = re.compile(r"^\|\s*[A-Z]\d+\s*\|.*$", re.MULTILINE)
SECTION_PATTERN = re.compile(r"^###\s+([A-Z]\d+)\s+—\s+(.+)$", re.MULTILINE)
SECTION_STATUS_PATTERN = re.compile(r"^-\s+Durum:\s*([A-Z_]+)\s*$", re.MULTILINE)


@dataclass
class Mvp:
    mvp_id: str
    title: str
    status: str
    section: str


@dataclass
class Plan:
    current: str
    mvps: dict[str, Mvp]

    def next_after_current(self) -> Mvp | None:
        """First not-yet-done MVP after the current one on the same track."""
        ids = list(self.mvps)
        track = self.current[0]
        for mvp_id in ids[ids.index(self.current) + 1 :]:
            mvp = self.mvps[mvp_id]
            if mvp_id[0] == track and mvp.status in {"TODO", "NEXT", "BLOCKED"}:
                return mvp
        return None


def parse_plan(text: str) -> Plan:
    current_matches = CURRENT_PATTERN.findall(text)
    if len(current_matches) != 1:
        raise ValueError("MVP plan needs exactly one 'Current MVP: <ID>' line")

    rows = ROW_PATTERN.findall(text)
    if not rows:
        raise ValueError("MVP plan summary table has no rows")
    # A row whose status cell carries extra words would silently drop out of every check.
    for line in ID_ROW_PATTERN.findall(text):
        if not ROW_PATTERN.match(line):
            raise ValueError(f"MVP table row does not parse (status cell must be one status word): {line[:80]}")
    sections = {}
    headings = list(SECTION_PATTERN.finditer(text))
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        sections[heading.group(1)] = text[heading.start() : end]

    mvps: dict[str, Mvp] = {}
    for mvp_id, title, status in rows:
        if mvp_id in mvps:
            raise ValueError(f"duplicate MVP ID {mvp_id}")
        mvps[mvp_id] = Mvp(mvp_id, title, status, sections.get(mvp_id, ""))
    return Plan(current_matches[0], mvps)


def check_plan(plan: Plan) -> None:
    """Raise ValueError when the table, sections and pointer disagree."""
    for mvp in plan.mvps.values():
        if mvp.status not in STATUSES:
            raise ValueError(f"{mvp.mvp_id}: unknown status {mvp.status}")
        if not mvp.section:
            raise ValueError(f"{mvp.mvp_id}: missing '### {mvp.mvp_id} — ...' section")
        section_status = SECTION_STATUS_PATTERN.findall(mvp.section)
        if section_status != [mvp.status]:
            raise ValueError(
                f"{mvp.mvp_id}: table status {mvp.status} != section status {section_status}"
            )

    if plan.current not in plan.mvps:
        raise ValueError(f"Current MVP {plan.current} is not in the table")
    if plan.mvps[plan.current].status not in {"NEXT", "IN_PROGRESS"}:
        raise ValueError(
            f"Current MVP {plan.current} must be NEXT or IN_PROGRESS, "
            f"not {plan.mvps[plan.current].status}"
        )

    for track in {mvp_id[0] for mvp_id in plan.mvps}:
        in_progress = [
            mvp_id
            for mvp_id, mvp in plan.mvps.items()
            if mvp_id[0] == track and mvp.status == "IN_PROGRESS"
        ]
        if len(in_progress) > 1:
            raise ValueError(f"track {track} has more than one IN_PROGRESS MVP: {in_progress}")
