"""Suspected-hazard zones and keep-out mask (pure Python + numpy, no ROS)."""

from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

SUSPECTED_HAZARD = 1  # HazardZone.SUSPECTED_HAZARD


@dataclass(frozen=True)
class ZonePolicy:
    version: str
    margin_m: float
    vertices: int
    mask_resolution_m: float
    mask_border_m: float
    mask_footprint_padding_m: float
    mask_ring_min_value: int

    @staticmethod
    def from_dict(d: dict) -> "ZonePolicy":
        return ZonePolicy(
            version=str(d["policy_version"]),
            margin_m=float(d["zone"]["margin_m"]),
            vertices=int(d["zone"]["vertices"]),
            mask_resolution_m=float(d["mask"]["resolution_m"]),
            mask_border_m=float(d["mask"]["border_m"]),
            mask_footprint_padding_m=float(d["mask"]["footprint_padding_m"]),
            mask_ring_min_value=int(d["mask"]["ring_min_value"]),
        )


@dataclass(frozen=True)
class FootprintRadii:
    """Inscribed and circumscribed radius of the Nav2 footprint around base_link (+ padding)."""
    inscribed_m: float
    circumscribed_m: float

    @staticmethod
    def from_footprint(points, padding_m: float) -> "FootprintRadii":
        pts = [(float(p[0]), float(p[1])) for p in points]
        inscribed = math.inf
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            dx, dy = bx - ax, by - ay
            t = min(max(-(ax * dx + ay * dy) / (dx * dx + dy * dy), 0.0), 1.0)
            inscribed = min(inscribed, math.hypot(ax + t * dx, ay + t * dy))
        circumscribed = max(math.hypot(x, y) for x, y in pts)
        return FootprintRadii(inscribed + padding_m, circumscribed + padding_m)


@dataclass(frozen=True)
class Zone:
    zone_id: str
    source_anomaly_id: str
    x: float
    y: float
    radius_m: float
    confidence: float

    def polygon(self, vertices: int) -> list[tuple[float, float]]:
        """Circumscribed polygon: the circle lies fully inside it."""
        r = self.radius_m / math.cos(math.pi / vertices)
        return [(self.x + r * math.cos(2 * math.pi * k / vertices), self.y + r * math.sin(2 * math.pi * k / vertices))
                for k in range(vertices)]


class ZoneBook:
    """Zones keyed by source anomaly; a zone only ever grows (union of observed extents)."""

    def __init__(self, policy: ZonePolicy):
        self.policy = policy
        self.zones: dict[str, Zone] = {}

    def update(self, anomaly_id: str, x: float, y: float, uncertainty_m: float, confidence: float) -> bool:
        """Create or grow the zone for an anomaly. Returns True if it changed."""
        radius = uncertainty_m + self.policy.margin_m
        old = self.zones.get(anomaly_id)
        if old is None:
            self.zones[anomaly_id] = Zone(f"zone-{anomaly_id}", anomaly_id, x, y, radius, confidence)
            return True
        # Smallest circle containing both the old zone and the new estimate.
        d = math.hypot(x - old.x, y - old.y)
        if d + radius <= old.radius_m + 1e-6:
            if confidence > old.confidence:
                self.zones[anomaly_id] = Zone(old.zone_id, anomaly_id, old.x, old.y, old.radius_m, confidence)
                return True
            return False
        if d + old.radius_m <= radius:
            nx, ny, nr = x, y, radius
        else:
            nr = (d + old.radius_m + radius) / 2.0
            t = (nr - old.radius_m) / d
            nx, ny = old.x + (x - old.x) * t, old.y + (y - old.y) * t
        self.zones[anomaly_id] = Zone(old.zone_id, anomaly_id, nx, ny, nr, max(confidence, old.confidence))
        return True

    def contains(self, xs, ys) -> np.ndarray:
        """Points inside any zone polygon (circle test; the polygon is circumscribed, so this is the
        inner circle - callers needing the polygon use polygon())."""
        xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
        inside = np.zeros(xs.shape, dtype=bool)
        for z in self.zones.values():
            inside |= (xs - z.x) ** 2 + (ys - z.y) ** 2 <= z.radius_m ** 2
        return inside


def keepout_mask(zones, policy: ZonePolicy, radii: FootprintRadii):
    """(origin_x, origin_y, width, height, data) raster for Nav2's KeepoutFilter.

    Humble applies costmap filters after the layer plugins, so the inflation layer
    never inflates a keep-out cell: NavFn planned base_link along the zone edge
    and the body crossed it (EXP_SURVEY_003 R14 regression, 0.44 m2 after the
    reaction time). The mask therefore carries the inflation itself: 100 (lethal)
    where base_link would put the inscribed footprint (+ padding) on the zone,
    then falling linearly to ring_min_value at the circumscribed radius, where
    no orientation can touch the zone. -1 (no information) leaves the costmap
    cell as it is everywhere else; 0 would overwrite an unobserved cell with
    free space in Humble's KeepoutFilter (measured on nav2_costmap_2d 1.1.20)."""
    zones = list(zones)
    if not zones:
        return None
    r = policy.mask_resolution_m
    reach = radii.circumscribed_m + r * math.sqrt(0.5)
    border = max(policy.mask_border_m, reach + r)
    x0 = math.floor((min(z.x - z.radius_m for z in zones) - border) / r) * r
    y0 = math.floor((min(z.y - z.radius_m for z in zones) - border) / r) * r
    x1 = max(z.x + z.radius_m for z in zones) + border
    y1 = max(z.y + z.radius_m for z in zones) + border
    width, height = int(math.ceil((x1 - x0) / r)), int(math.ceil((y1 - y0) / r))
    cx = x0 + (np.arange(width) + 0.5) * r
    cy = y0 + (np.arange(height) + 0.5) * r
    gx, gy = np.meshgrid(cx, cy)
    # Distance from each cell centre to the nearest zone circle (negative inside);
    # half a cell diagonal is taken off so any cell touching a band counts.
    gap = np.full(gx.shape, np.inf)
    for z in zones:
        gap = np.minimum(gap, np.hypot(gx - z.x, gy - z.y) - z.radius_m)
    gap -= r * math.sqrt(0.5)
    data = np.full(gx.shape, -1, dtype=np.int16)
    ring = (gap > radii.inscribed_m) & (gap <= radii.circumscribed_m)
    span = max(radii.circumscribed_m - radii.inscribed_m, 1e-6)
    low = policy.mask_ring_min_value
    data[ring] = np.round(99 - (99 - low) * (gap[ring] - radii.inscribed_m) / span)
    data[gap <= radii.inscribed_m] = 100
    return x0, y0, width, height, data.astype(np.int8)
