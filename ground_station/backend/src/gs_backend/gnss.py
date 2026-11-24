"""Low-GNSS-fix guard (W06): may the Ground Station claim an absolute position?

Rule: an absolute (WGS84) position is shown or used only with an RTK *fixed*
solution. Anything else (no fix, plain GNSS, RTK float, unknown) blocks it,
and the screen stays on local_map.

Contract 1.1.0 telemetry_pose has NO fix-quality field, so today the fix is
always "unknown" and the guard is always on. That is intended: no field, no
claim. When the team adds a fix field (open question to Oğuzhan), only
`fix_quality()` changes; the guard and its users stay the same.
The frontend mirrors this rule in src/gnss.ts.
"""

from __future__ import annotations

FIX_QUALITIES = ("unknown", "none", "gnss", "rtk_float", "rtk_fixed")
ALLOWED_FIX = "rtk_fixed"

FIX_TEXT = {
    "unknown": "bilinmiyor",
    "none": "fix yok",
    "gnss": "GNSS (RTK değil)",
    "rtk_float": "RTK float",
    "rtk_fixed": "RTK fixed",
}


def fix_quality(wgs84_data: dict | None) -> str:
    """Fix quality of a WGS84 pose. The schema has no such field yet -> unknown."""
    return "unknown"


def gnss_guard(wgs84_data: dict | None) -> dict:
    fix = fix_quality(wgs84_data)
    allowed = fix == ALLOWED_FIX
    if allowed:
        reason = "RTK fixed: mutlak konum kullanılabilir."
    elif fix == "unknown":
        reason = "GNSS fix kalitesi bilinmiyor (telemetry_pose şemasında fix alanı yok)."
    else:
        reason = f"GNSS fix düşük ({FIX_TEXT[fix]})."
    return {
        "fix": fix,
        "fix_text": FIX_TEXT[fix],
        "absolute_allowed": allowed,
        "wgs84_received": wgs84_data is not None,
        "reason": reason if allowed else reason + " Mutlak konum gösterilmez; yalnızca local_map.",
    }
