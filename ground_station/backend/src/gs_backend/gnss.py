"""Low-GNSS-fix guard (W06) and RTK-over-local-map check (W12).

Rule: an absolute (WGS84) position is shown or used only with an RTK *fixed*
solution. Anything else (no fix, plain GNSS, RTK float, unknown) blocks it,
and the screen stays on local_map.

MQTT 1.2.0 telemetry_pose had no fix-quality field, so the fix was always
"unknown". MQTT 1.3.0 (W12 proposal, GS-RTK-PREP-001) adds an optional
`gnss` object to the WGS84 pose; when it is missing the fix is still
"unknown" and nothing changes.

W12: with RTK fixed AND a valid, fresh `navigation_georeference` (where the
map frame sits on Earth), the RTK position is turned into map metres and
compared with the rover's own map pose. The gap is shown, never hidden, and
nothing is corrected with it. WGS84 commands stay disabled either way.
The frontend mirrors this in src/gnss.ts.
"""

from __future__ import annotations

import math

FIX_QUALITIES = ("unknown", "none", "gnss", "rtk_float", "rtk_fixed")
ALLOWED_FIX = "rtk_fixed"

FIX_TEXT = {
    "unknown": "bilinmiyor",
    "none": "fix yok",
    "gnss": "GNSS (RTK değil)",
    "rtk_float": "RTK float",
    "rtk_fixed": "RTK fixed",
}

# Receiver fix_type (MQTT 1.3.0) -> guard quality. single and dgps are both "not RTK".
FIX_FROM_RECEIVER = {"none": "none", "single": "gnss", "dgps": "gnss",
                     "rtk_float": "rtk_float", "rtk_fixed": "rtk_fixed"}

METHOD_TEXT = {
    "none": "yok",
    "sim_world_origin": "simülasyon dünya başlangıcı",
    "gnss_alignment": "GNSS hizalaması",
    "surveyed": "ölçülmüş nokta",
}

# Above this the screen warns that RTK and the local map disagree (W12).
GAP_WARN_M = 0.5

# WGS84 ellipsoid: metres per radian of latitude / longitude near a point.
_A = 6378137.0
_E2 = 6.69437999014e-3


def _radii(lat_deg: float) -> tuple[float, float]:
    s = math.sin(math.radians(lat_deg))
    w = 1.0 - _E2 * s * s
    return _A * (1.0 - _E2) / w ** 1.5, _A / math.sqrt(w)  # meridian, prime vertical


def map_to_wgs84(georef: dict, x_m: float, y_m: float) -> tuple[float, float]:
    """Map metres -> (lat, lon) with the rover's georeference. Flat over a few km."""
    h = math.radians(georef["map_x_heading_deg"])
    east = x_m * math.sin(h) - y_m * math.cos(h)
    north = x_m * math.cos(h) + y_m * math.sin(h)
    lat0, lon0 = georef["origin"]["latitude_deg"], georef["origin"]["longitude_deg"]
    m, n = _radii(lat0)
    return (lat0 + math.degrees(north / m),
            lon0 + math.degrees(east / (n * math.cos(math.radians(lat0)))))


def wgs84_to_map(georef: dict, lat: float, lon: float) -> tuple[float, float]:
    """(lat, lon) -> map metres, the inverse of map_to_wgs84."""
    lat0, lon0 = georef["origin"]["latitude_deg"], georef["origin"]["longitude_deg"]
    m, n = _radii(lat0)
    north = math.radians(lat - lat0) * m
    east = math.radians(lon - lon0) * n * math.cos(math.radians(lat0))
    h = math.radians(georef["map_x_heading_deg"])
    return east * math.sin(h) + north * math.cos(h), -east * math.cos(h) + north * math.sin(h)


def fix_quality(wgs84_data: dict | None) -> str:
    """Fix quality of a WGS84 pose; no `gnss` object (MQTT 1.2.0 rovers) -> unknown."""
    gnss = (wgs84_data or {}).get("gnss")
    if not gnss:
        return "unknown"
    return FIX_FROM_RECEIVER.get(gnss.get("fix_type"), "unknown")


def georef_state(georef: dict | None, stale: bool = False) -> dict:
    if georef is None:
        return {"received": False, "usable": False, "text": "coğrafi referans gelmedi"}
    usable = bool(georef.get("valid")) and not stale
    text = METHOD_TEXT.get(georef.get("method"), georef.get("method", "?"))
    if not georef.get("valid"):
        text += " (geçersiz)"
    elif stale:
        text += " (bayat)"
    return {
        "received": True,
        "usable": usable,
        "method": georef.get("method"),
        "rms_m": georef.get("rms_m"),
        "text": text,
    }


def gnss_guard(wgs84_data: dict | None, georef: dict | None = None,
               local_pose: dict | None = None, georef_stale: bool = False) -> dict:
    fix = fix_quality(wgs84_data)
    allowed = fix == ALLOWED_FIX
    if allowed:
        reason = "RTK fixed: mutlak konum kullanılabilir."
    elif fix == "unknown":
        reason = "GNSS fix kalitesi bilinmiyor (konumda gnss alanı yok)."
    else:
        reason = f"GNSS fix düşük ({FIX_TEXT[fix]})."
    gnss = (wgs84_data or {}).get("gnss") or {}
    geo = georef_state(georef, georef_stale)
    overlap = None
    if allowed and geo["usable"] and wgs84_data is not None:
        rx, ry = wgs84_to_map(georef, wgs84_data["pose"]["latitude_deg"], wgs84_data["pose"]["longitude_deg"])
        overlap = {"rtk_map": {"x_m": round(rx, 3), "y_m": round(ry, 3)}, "gap_m": None, "warn": False}
        if local_pose is not None:
            gap = math.hypot(rx - local_pose["pose"]["x_m"], ry - local_pose["pose"]["y_m"])
            overlap.update(gap_m=round(gap, 3), warn=gap > GAP_WARN_M)
    return {
        "fix": fix,
        "fix_text": FIX_TEXT[fix],
        "absolute_allowed": allowed,
        "wgs84_received": wgs84_data is not None,
        "accuracy_m": gnss.get("horizontal_accuracy_m"),
        "satellites": gnss.get("satellites_used"),
        "reason": reason if allowed else reason + " Mutlak konum gösterilmez; yalnızca local_map.",
        "georeference": geo,
        "overlap": overlap,  # W12: RTK position in map metres + gap to the map pose; None = cannot compare
    }
