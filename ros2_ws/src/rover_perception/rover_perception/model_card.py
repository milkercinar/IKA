"""Model cards: everything model-specific that the detector, node and evaluator need.

A card (YAML under ai/models/) names the ONNX file's sha256, the model/dataset version labels
the Gateway receives, the mapping from the ONNX logit index to the dataset `class_id`, and the
measured score threshold. Switching models changes the card, not the code.
"""

from __future__ import annotations

from pathlib import Path

import yaml

REQUIRED = ("model_version", "dataset_version", "onnx_sha256", "logit_index_to_class", "score_threshold")


def load_card(path: str | Path) -> dict:
    card = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    missing = [key for key in REQUIRED if key not in card]
    if missing:
        raise ValueError(f"model card {path} misses {missing}")
    mapping = {int(index): str(name) for index, name in card["logit_index_to_class"].items()}
    if len(set(mapping.values())) != len(mapping):
        raise ValueError(f"model card {path}: a class_id is mapped from two logit indices")
    card["logit_index_to_class"] = mapping
    card["score_threshold"] = float(card["score_threshold"])
    return card
