"""EXP_NAV_082: every navigation tree ends its plan step with the Smac 2D fallback, and that planner keeps the
GridBased rules (exact goal tolerance, unknown cells allowed). Static checks on the shipped config."""

import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

PKG = Path(__file__).resolve().parents[1]
NAV2 = yaml.safe_load((PKG / "config" / "nav2_simulation.yaml").read_text())
PLANNER = NAV2["planner_server"]["ros__parameters"]
TREES = [
    PKG / "behavior_trees" / "navigate_to_pose.xml",
    PKG / "behavior_trees" / "navigate_through_poses.xml",
    PKG.parent / "rover_survey" / "behavior_trees" / "survey_navigate_to_pose.xml",
]


def plan_ids(tree_path):
    root = ET.parse(tree_path).getroot()
    nodes = [n for n in root.iter() if n.tag in ("ComputePathToPose", "ComputePathThroughPoses")]
    return [n.get("planner_id") for n in nodes], root


def test_smac_fallback_is_loaded_and_matches_gridbased_rules():
    assert PLANNER["planner_plugins"][-1] == "GridBasedSmac"
    smac, navfn = PLANNER["GridBasedSmac"], PLANNER["GridBased"]
    assert smac["plugin"] == "nav2_smac_planner/SmacPlanner2D"
    assert smac["tolerance"] == navfn["tolerance"]
    assert smac["allow_unknown"] is navfn["allow_unknown"] is True
    assert smac["downsample_costmap"] is False
    assert 0 < smac["max_planning_time"] <= 1.0  # replanning runs at 1 Hz


def test_every_tree_tries_navfn_first_and_smac_last_in_one_fallback():
    for path in TREES:
        ids, root = plan_ids(path)
        assert ids[0] == "GridBased", path.name
        assert ids[-1] == "GridBasedSmac", path.name
        assert ids.count("GridBasedSmac") == 1, path.name
        parents = {c: p for p in root.iter() for c in p}
        smac = [n for n in root.iter() if n.get("planner_id") == "GridBasedSmac"][0]
        first = [n for n in root.iter() if n.get("planner_id") == "GridBased"][0]
        assert parents[smac].tag == "Fallback" and parents[smac] is parents[first], path.name


def test_survey_tree_has_no_wide_tolerance_planner():
    ids, _ = plan_ids(TREES[2])
    assert "GridBasedApproach" not in ids
