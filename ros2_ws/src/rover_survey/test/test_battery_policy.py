"""R12 low-battery policy of the survey node (no simulator; ADR 2026-11-24, owner decision C + A)."""

import math
import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
import pytest
import rclpy
from rclpy.parameter import Parameter
from sensor_msgs.msg import BatteryState
import yaml

from rover_survey.coverage import EvidenceGrid
from rover_survey.survey_node import STOP_OUTCOMES, SurveyNode

DIMENSIONS = Path(get_package_share_directory("rover_description")) / "config" / "sandbox_dimensions.yaml"
POLICY = Path(get_package_share_directory("rover_survey")) / "config" / "survey_simulation.yaml"


@pytest.fixture
def node():
    os.environ.setdefault("ROS_DOMAIN_ID", "79")
    rclpy.init()
    instance = SurveyNode(parameter_overrides=[Parameter("dimensions_file", value=str(DIMENSIONS))])
    instance.grid = EvidenceGrid([(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0)], instance.policy)
    yield instance
    instance.destroy_node()
    rclpy.shutdown()


def battery(pct, present=True):
    msg = BatteryState()
    msg.percentage = pct / 100.0 if not math.isnan(pct) else float("nan")
    msg.present = present
    return msg


def test_thresholds_come_from_the_policy_file(node):
    cfg = yaml.safe_load(POLICY.read_text(encoding="utf-8"))["battery"]
    assert (node.battery_warning, node.battery_critical_pct) == (cfg["warning_pct"], cfg["critical_pct"])
    assert 0.0 < node.battery_critical_pct < node.battery_warning <= 100.0


def test_unknown_or_absent_pack_never_stops_a_survey(node):
    node.on_battery(battery(float("nan")))
    assert node.battery_pct is None and not node.battery_critical()
    node.on_battery(battery(5.0, present=False))
    assert node.battery_pct is None and not node.battery_critical()


def test_warning_logs_once_and_critical_stops_except_during_the_retreat(node):
    node.on_battery(battery(node.battery_warning - 1.0))
    assert node.battery_warned and not node.battery_critical()
    node.on_battery(battery(node.battery_critical_pct))
    assert node.battery_critical()
    node.retreating = True
    assert not node.battery_critical()  # the retreat itself is never stopped by the battery
    node.retreating = False
    node.on_battery(battery(50.0))
    assert not node.battery_critical()


def test_battery_critical_is_a_stop_outcome():
    assert "battery_critical" in STOP_OUTCOMES and "cancelled" in STOP_OUTCOMES


def test_retreat_without_an_own_track_holds_in_place(node):
    node.breadcrumbs = []
    assert "holds where it stood" in node.retreat_to_start(handle=None)


def test_readings_count_only_while_a_survey_runs(node):
    """R12 EXP_SURVEY_008 b1: a refused survey recorded 0.08 m2; a finished survey's grid grew later."""
    from rover_interfaces.msg import GroundDetectorReading
    reading = GroundDetectorReading()
    reading.header.stamp = node.get_clock().now().to_msg()
    node.accepting = False
    node.on_reading(reading)
    assert len(node.pending) == 0
    node.accepting = True
    node.on_reading(reading)
    assert len(node.pending) == 1
