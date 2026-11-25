"""Unit tests for the EXP_FUSION_005 edge-aware false-alarm rule (numpy only):
python3 -m pytest ai/eval/test_edge_false_alarms.py"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_perception_motion import edge_false_alarms, inside_share  # noqa: E402

W, H = 1280, 720


def test_object_cut_at_the_image_edge_is_not_a_false_alarm():
    person = (0.0, 200.0, 60.0, 500.0)                 # projected box clipped at the left edge
    assert edge_false_alarms([(0.0, 220.0, 44.0, 410.0)], ["person"], [0.83], {"person": person}, 0.5, W, H) == []


def test_phantom_wrong_class_and_duplicate_are_false_alarms():
    objects = {"person": (600.0, 200.0, 700.0, 600.0), "backpack": None}
    fas = edge_false_alarms(
        [(610.0, 210.0, 690.0, 590.0), (612.0, 215.0, 688.0, 580.0), (100.0, 100.0, 150.0, 150.0), (620.0, 300.0, 680.0, 400.0)],
        ["person", "person", "person", "truck"], [0.9, 0.6, 0.7, 0.5], objects, 0.5, W, H)
    assert sorted((f["class"], f["score"]) for f in fas) == [("person", 0.6), ("person", 0.7), ("truck", 0.5)]


def test_inside_share_and_edge_flag():
    assert inside_share((0, 0, 10, 10), (0, 0, 5, 10)) == 0.5
    fa = edge_false_alarms([(1270.0, 100.0, 1280.0, 200.0)], ["car"], [0.6], {}, 0.5, W, H)
    assert fa[0]["touches_edge"] is True
