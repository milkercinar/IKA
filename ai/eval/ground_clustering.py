#!/usr/bin/env python3
"""
Backward-compatible re-export wrapper for ground_clustering.

The single source of truth lives in
ros2_ws/src/rover_ground_anomaly/rover_ground_anomaly/ground_clustering.py
so offline evaluation and the live ROS 2 node share one implementation while
keeping rover_perception free of rover_interfaces dependencies.
"""

from __future__ import annotations

import sys
from pathlib import Path

_ANOMALY_PKG_ROOT = Path(__file__).resolve().parents[2] / "ros2_ws" / "src" / "rover_ground_anomaly"
if str(_ANOMALY_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_ANOMALY_PKG_ROOT))

from rover_ground_anomaly.ground_clustering import (  # noqa: E402, F401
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
