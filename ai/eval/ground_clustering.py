#!/usr/bin/env python3
"""
Backward-compatible re-export wrapper for ground_clustering.

The single source of truth lives in
ros2_ws/src/rover_perception/rover_perception/ground_clustering.py
so offline evaluation and the live ROS 2 node share one implementation.
"""

from __future__ import annotations

import sys
from pathlib import Path

_PERCEPTION_PKG_ROOT = Path(__file__).resolve().parents[2] / "ros2_ws" / "src" / "rover_perception"
if str(_PERCEPTION_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_PERCEPTION_PKG_ROOT))

from rover_perception.ground_clustering import (  # noqa: E402, F401
    HEALTH_DEGRADED,
    HEALTH_FAULT,
    HEALTH_OK,
    HEALTH_UNKNOWN,
    DeterministicGroundFilter,
    GroundAnomalyCluster,
    GroundReading,
    IncrementalAnomalyTracker,
    SpatialTemporalClusterer,
    build_perception_payload,
)

__all__ = [
    "HEALTH_DEGRADED",
    "HEALTH_FAULT",
    "HEALTH_OK",
    "HEALTH_UNKNOWN",
    "DeterministicGroundFilter",
    "GroundAnomalyCluster",
    "GroundReading",
    "IncrementalAnomalyTracker",
    "SpatialTemporalClusterer",
    "build_perception_payload",
]
