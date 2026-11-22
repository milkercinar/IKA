"""R14 suspected-hazard zones and keep-out mask (no ROS graph)."""

import math
from pathlib import Path

import numpy as np
import pytest
import yaml

from rover_hazard.hazard_core import Zone, ZoneBook, ZonePolicy, keepout_mask

PKG = Path(__file__).resolve().parents[1]
POLICY = ZonePolicy.from_dict(yaml.safe_load((PKG / "config" / "hazard_simulation.yaml").read_text()))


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
    x0, y0, w, h, data = keepout_mask(book.zones.values(), POLICY)
    r = POLICY.mask_resolution_m
    cx = x0 + (np.arange(w) + 0.5) * r
    cy = y0 + (np.arange(h) + 0.5) * r
    gx, gy = np.meshgrid(cx, cy)
    inside = book.contains(gx, gy)
    assert np.all(data[inside] == 100)
    assert np.any(data == -1) and not np.any(data == 0)  # border: no information, never 'free'
    assert set(np.unique(data)) <= {-1, 100}
    assert keepout_mask([], POLICY) is None
