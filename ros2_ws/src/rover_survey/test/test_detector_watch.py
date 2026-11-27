"""R12 detector watch of the survey node (no simulator): silence counts as a failing detector."""

import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
import pytest
import rclpy
from rclpy.parameter import Parameter

from rover_survey.coverage import EvidenceGrid, LOCALIZATION_NOT_CURRENT
from rover_survey.survey_node import SurveyNode

DIMENSIONS = Path(get_package_share_directory("rover_description")) / "config" / "sandbox_dimensions.yaml"


@pytest.fixture
def node():
    os.environ.setdefault("ROS_DOMAIN_ID", "79")
    rclpy.init()
    instance = SurveyNode(parameter_overrides=[Parameter("dimensions_file", value=str(DIMENSIONS))])
    instance.grid = EvidenceGrid([(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0)], instance.policy)
    yield instance
    instance.destroy_node()
    rclpy.shutdown()


def test_silence_counts_as_failing_and_old_valid_readings_are_no_recovery(node):
    node.recent_valid.extend([True] * 10)
    node.last_reading_at = node.sim_now()
    assert not node.detector_silent()
    assert not node.detector_failing()
    assert node.detector_recovered()
    node.last_reading_at = node.sim_now() - node.detector_silence - 0.5
    assert node.detector_silent()
    assert node.detector_failing()
    assert not node.detector_recovered()
    assert node.invalid_cause() == "no detector readings (detector silent)"
    assert node.hold_label() == "detector_silent"


def test_readings_again_recover_and_the_cause_follows_the_last_invalid_reason(node):
    node.last_reading_at = node.sim_now()
    node.recent_valid.extend([False] * 5)
    node.last_invalid_reason = LOCALIZATION_NOT_CURRENT
    assert node.detector_failing()
    assert node.invalid_cause() == "map pose not current (localization lost)"
    assert node.hold_label() == "localization_lost"
    node.recent_valid.extend([True] * node.recover_streak)
    assert node.detector_recovered()
    node.last_invalid_reason = "detector health not OK"
    assert node.invalid_cause() == "detector samples not valid"
    assert node.hold_label() == "detector_failed"


def test_no_survey_is_never_silent(node):
    node.grid = None
    node.last_reading_at = 0.0
    assert not node.detector_silent()
