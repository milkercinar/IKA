"""R14 suspected-hazard zones and keep-out mask (no ROS graph)."""

import math
from pathlib import Path

import numpy as np
import pytest
import yaml

from rover_hazard.hazard_core import FootprintRadii, Zone, ZoneBook, ZonePolicy, keepout_mask

PKG = Path(__file__).resolve().parents[1]
POLICY = ZonePolicy.from_dict(yaml.safe_load((PKG / "config" / "hazard_simulation.yaml").read_text()))
REPO = PKG.parents[2]
FOOTPRINT = yaml.safe_load((REPO / "config" / "simulation" / "sandbox_dimensions.yaml").read_text())[
    "base_envelope"]["navigation_footprint_xy_m"]
RADII = FootprintRadii.from_footprint(FOOTPRINT, POLICY.mask_footprint_padding_m)


def test_zone_radius_is_uncertainty_plus_margin():
    book = ZoneBook(POLICY)
    assert book.update("anomaly-001", 3.0, 1.5, 0.25, 0.6)
    zone = book.zones["anomaly-001"]
    assert zone.radius_m == pytest.approx(0.25 + POLICY.margin_m)
    assert zone.zone_id == "zone-anomaly-001"


def test_polygon_circumscribes_the_circle():
    zone = Zone("z", "a", 1.0, 2.0, 0.5, 0.5)
    poly = zone.polygon(POLICY.vertices)
    assert len(poly) == POLICY.vertices
    # Edge midpoints lie at the radius: the circle is inside the polygon.
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        assert math.hypot((x1 + x2) / 2 - 1.0, (y1 + y2) / 2 - 2.0) == pytest.approx(0.5, abs=1e-9)


def test_zones_only_grow():
    book = ZoneBook(POLICY)
    book.update("a", 3.0, 1.5, 0.30, 0.5)
    first = book.zones["a"]
    assert not book.update("a", 3.0, 1.5, 0.20, 0.4)          # tighter estimate: zone kept
    assert book.zones["a"] == first
    assert book.update("a", 3.3, 1.5, 0.30, 0.6)               # moved estimate: zone grows to hold both
    grown = book.zones["a"]
    assert grown.radius_m > first.radius_m
    for x, y, r in ((first.x, first.y, first.radius_m), (3.3, 1.5, 0.30 + POLICY.margin_m)):
        assert math.hypot(x - grown.x, y - grown.y) + r <= grown.radius_m + 1e-6
    assert grown.confidence == 0.6


def test_keepout_mask_covers_every_zone_cell():
    book = ZoneBook(POLICY)
    book.update("a", 3.0, 1.5, 0.25, 0.5)
    book.update("b", -1.0, 4.0, 0.40, 0.5)
    x0, y0, w, h, data = keepout_mask(book.zones.values(), POLICY, RADII)
    r = POLICY.mask_resolution_m
    cx = x0 + (np.arange(w) + 0.5) * r
    cy = y0 + (np.arange(h) + 0.5) * r
    gx, gy = np.meshgrid(cx, cy)
    inside = book.contains(gx, gy)
    assert np.all(data[inside] == 100)
    assert np.any(data == -1) and not np.any(data == 0)  # border: no information, never 'free'
    assert set(np.unique(data)) <= {-1, 100} | set(range(POLICY.mask_ring_min_value, 100))
    assert keepout_mask([], POLICY, RADII) is None


def test_footprint_radii_and_padding_match_nav2():
    """Inscribed: the hull side 0.386 m; circumscribed: the module corner (0.85, 0.2) = 0.873 m;
    the padding is the one Nav2's global costmap applies to the same footprint."""
    nav2 = yaml.safe_load((REPO / "ros2_ws" / "src" / "rover_navigation" / "config" / "nav2_simulation.yaml")
                          .read_text())
    padding = nav2["global_costmap"]["global_costmap"]["ros__parameters"]["footprint_padding"]
    assert POLICY.mask_footprint_padding_m == padding
    radii = FootprintRadii.from_footprint(FOOTPRINT, 0.0)
    assert radii.inscribed_m == pytest.approx(0.386, abs=1e-3)
    assert radii.circumscribed_m == pytest.approx(math.hypot(0.85, 0.2), abs=1e-3)


def test_mask_carries_the_inflation_nav2_does_not_apply_to_filters():
    """Base_link on a lethal cell would put the inscribed footprint on the zone; on a ring
    cell some heading touches it; beyond the circumscribed radius nothing does (-1)."""
    book = ZoneBook(POLICY)
    book.update("a", 3.0, 1.5, 0.20, 0.5)
    radius = book.zones["a"].radius_m
    x0, y0, w, h, data = keepout_mask(book.zones.values(), POLICY, RADII)
    r = POLICY.mask_resolution_m

    def value(x, y):
        return int(data[int((y - y0) / r), int((x - x0) / r)])

    assert value(3.0 + radius + RADII.inscribed_m - 0.05, 1.5) == 100
    ring = value(3.0 + radius + (RADII.inscribed_m + RADII.circumscribed_m) / 2 + 0.1, 1.5)
    assert POLICY.mask_ring_min_value <= ring < 100
    assert value(3.0 + radius + RADII.circumscribed_m + 0.35, 1.5) == -1
    # Monotonic: never cheaper closer to the zone.
    row = data[int((1.5 - y0) / r)].astype(int)
    xs = x0 + (np.arange(w) + 0.5) * r
    east = row[xs >= 3.0]
    known = east[east >= 0]
    assert np.all(np.diff(known) <= 0)
