"""Shape check for a survey polygon before it is sent (W09, GS-E2E-DEMO-001).

The survey_area schema only says "at least 3 corners"; it cannot see a bow-tie
or a polygon that is a line. The screen already blocks those (frontend
survey.ts polygonProblem); this is the same rule on the backend, so a request
that does not come from the map (an API call, a script, an approved draft)
cannot send a shape the screen would refuse. GS-side check only: the wire
contract does not change, and the rover still checks the area itself.
"""

from __future__ import annotations

MIN_AREA_M2 = 1.0  # same number as frontend survey.ts


def _points(boundary: list[dict]) -> list[tuple[float, float]] | None:
    try:
        return [(float(p["x_m"]), float(p["y_m"])) for p in boundary]
    except (KeyError, TypeError, ValueError):
        return None  # malformed corner: left to the schema check (SCHEMA_INVALID)


def area_m2(points: list[tuple[float, float]]) -> float:
    twice = 0.0
    for i, (ax, ay) in enumerate(points):
        bx, by = points[(i + 1) % len(points)]
        twice += ax * by - bx * ay
    return abs(twice) / 2


def _side(p, q, r) -> int:
    v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return (v > 0) - (v < 0)


def self_crosses(points: list[tuple[float, float]]) -> bool:
    """True when two non-neighbouring edges cross (a "bow tie")."""
    n = len(points)
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue  # first and last edge share a corner
            a, b = points[i], points[(i + 1) % n]
            c, d = points[j], points[(j + 1) % n]
            if _side(a, b, c) * _side(a, b, d) < 0 and _side(c, d, a) * _side(c, d, b) < 0:
                return True
    return False


def polygon_problem(boundary: list[dict]) -> str | None:
    """None = the shape may be sent; otherwise a short Turkish reason (same words as the screen)."""
    points = _points(boundary)
    if points is None:
        return None
    if len(points) < 3:
        return "En az 3 köşe gerekli"
    if self_crosses(points):
        return "Kenarlar birbirini kesiyor"
    if area_m2(points) < MIN_AREA_M2:
        return "Alan 1 m²'den küçük"
    return None
