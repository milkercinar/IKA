"""Every model card in ai/models loads and maps only to dataset class_ids (no model file needed)."""

from pathlib import Path
import sys

import pytest
import yaml

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rover_perception.model_card import load_card  # noqa: E402

CARDS = sorted((REPO / "ai" / "models").glob("*.yaml"))
CLASS_IDS = {c["class_id"] for c in yaml.safe_load(
    (REPO / "ai" / "datasets" / "dataset_v0.2" / "metadata" / "classes.yaml").read_text(encoding="utf-8"))["classes"]}


def test_cards_exist():
    assert len(CARDS) >= 2


@pytest.mark.parametrize("path", CARDS, ids=lambda p: p.stem)
def test_card_is_consistent(path):
    card = load_card(path)
    assert path.stem == card["model_version"]
    assert set(card["logit_index_to_class"].values()) == CLASS_IDS
    assert len(card["onnx_sha256"]) == 64 and int(card["onnx_sha256"], 16) >= 0
    assert 0.0 < card["score_threshold"] < 1.0


def test_duplicate_class_is_rejected(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("model_version: x\ndataset_version: y\nonnx_sha256: z\nscore_threshold: 0.5\n"
                   "logit_index_to_class: {0: person, 1: person}\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_card(bad)
