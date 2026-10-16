#!/usr/bin/env python3
"""Reject drift from the explicit no-hardware, simulation-only current state."""

from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    bom = yaml.safe_load(
        (ROOT / "config" / "hardware" / "bom.yaml").read_text(encoding="utf-8")
    )
    interfaces = yaml.safe_load(
        (ROOT / "compatibility" / "hardware_interfaces.yaml").read_text(
            encoding="utf-8"
        )
    )

    for name, registry in {"bom": bom, "hardware_interfaces": interfaces}.items():
        require(
            registry["status"] == "simulation_only_no_project_hardware",
            f"{name}: current hardware status drift",
        )
        require(
            registry["physical_inventory"] == "none_received_or_verified",
            f"{name}: physical inventory must remain explicitly empty",
        )
        require(
            registry["canonical_selection"] == "none",
            f"{name}: canonical selection must remain none",
        )
        require(
            registry["current_operating_mode"] == "simulation_only",
            f"{name}: operating mode must remain simulation_only",
        )
        require(
            "oguzhan_explicit_confirmation" in registry["state_change_authority"],
            f"{name}: state-change authority drift",
        )

    for component, state in bom["components"].items():
        require(
            state["selection_state"] == "requirement_only",
            f"{component}: requirement category was presented as a selection",
        )
        require(
            state["physical_state"] == "not_present",
            f"{component}: physical state changed without hardware-state ADR update",
        )
        require(state["model"] == "TBD", f"{component}: model was invented/selected")

    required_docs = [
        "AGENTS.md",
        "AI_CONTEXT.md",
        "AI_AGENT_GUIDE.md",
        "AI_INSTRUCTIONS.md",
        "README.md",
        "PROJECT_STATUS.md",
        "docs/01_team/ONBOARDING_OGUZHAN.md",
        "docs/01_team/ONBOARDING_AI_PERCEPTION.md",
        "docs/01_team/ONBOARDING_ZEYNEP.md",
        "docs/01_team/ONBOARDING_MECHANICAL.md",
        "docs/01_team/ONBOARDING_ELECTRICAL_ELECTRONICS.md",
        "docs/01_team/ONBOARDING_ADVISOR.md",
        "people/mustafa_ilker_cinar/PROFILE.md",
        "people/nisa_koyak/PROFILE.md",
        "people/baran_azabagaoglu/PROFILE.md",
        "workspaces/ai_perception/CONTRACT_USAGE.md",
        "workspaces/rover_core/CONTRACT_USAGE.md",
        "workspaces/ground_station/CONTRACT_USAGE.md",
        "workspaces/mechanical/CONTRACT_USAGE.md",
        "workspaces/electrical_electronics/CONTRACT_USAGE.md",
    ]
    for relative in required_docs:
        text = (ROOT / relative).read_text(encoding="utf-8")
        require(
            "CURRENT_HARDWARE_STATE.md" in text,
            f"{relative}: must point AI to current hardware truth",
        )
        require(
            "simulation" in text.casefold(),
            f"{relative}: must describe current simulation mode",
        )

    current_state = (
        ROOT / "docs" / "03_hardware" / "CURRENT_HARDWARE_STATE.md"
    ).read_text(encoding="utf-8")
    for phrase in (
        "SIMULATION_ONLY",
        "Fiziksel donanım yok",
        "requirements/categories are not inventory",
        "Oğuzhan",
    ):
        require(phrase in current_state, f"current state authority missing: {phrase}")

    print(
        f"validated simulation-only/no-hardware state across {len(bom['components'])} "
        f"future component categories and {len(required_docs)} AI entry documents"
    )


if __name__ == "__main__":
    main()
