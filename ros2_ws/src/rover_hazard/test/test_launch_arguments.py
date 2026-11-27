"""sim.launch.py includes survey.launch.py and hazard.launch.py in one scope.

Included launch files share launch configurations, so an argument name both
declare (other than use_sim_time) leaks from one into the other: the hazard
node once read the survey policy file through a shared "policy_file" argument
(EXP_HAZARD_001 first run).
"""

import importlib.util
import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory, PackageNotFoundError
from launch.actions import DeclareLaunchArgument
import pytest

HAZARD_LAUNCH = Path(__file__).resolve().parents[1] / "launch" / "hazard.launch.py"


def declared(path):
    spec = importlib.util.spec_from_file_location(f"launch_{abs(hash(str(path)))}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return {e.name for e in module.generate_launch_description().entities if isinstance(e, DeclareLaunchArgument)}


def test_hazard_launch_arguments_do_not_collide_with_the_survey_launch():
    try:
        survey = Path(get_package_share_directory("rover_survey")) / "launch" / "survey.launch.py"
    except PackageNotFoundError:
        pytest.skip("rover_survey not installed")
    if not os.path.exists(survey):
        pytest.skip("survey.launch.py not installed")
    shared = (declared(HAZARD_LAUNCH) & declared(survey)) - {"use_sim_time"}
    assert not shared, shared
