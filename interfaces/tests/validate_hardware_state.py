#!/usr/bin/env python3
"""Reject drift from the partial-physical, simulation-primary hardware truth."""

from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    bom = yaml.safe_load((ROOT / "config/hardware/bom.yaml").read_text(encoding="utf-8"))
    interfaces = yaml.safe_load(
        (ROOT / "compatibility/hardware_interfaces.yaml").read_text(encoding="utf-8")
    )

    for name, registry in {"bom": bom, "hardware_interfaces": interfaces}.items():
        require(registry["status"] == "partial_physical_platform_reported_present_unverified", f"{name}: partial-platform status drift")
        require(registry["physical_inventory"] == "partial_reported_present_unverified", f"{name}: physical inventory state drift")
        require(registry["canonical_selection"] == "partial_existing_platform_pending_identification", f"{name}: canonical selection state drift")
        require(registry["current_operating_mode"] == "simulation_primary_physical_preintegration", f"{name}: operating mode drift")
        require("oguzhan_explicit_confirmation" in registry["state_change_authority"], f"{name}: state-change authority drift")

    present = {
        "tracked_chassis", "motors", "motor_drivers", "battery", "manual_rc_system",
        "embedded_compute", "microcontrollers_and_small_components",
    }
    absent_or_unconfirmed = {
        "lidar_4d_3d", "ground_detector", "imu", "gnss_rtk", "camera_rgb_set", "field_network",
    }
    safety_tbd = {
        "emergency_stop", "main_key_switch", "main_contactor", "main_and_branch_fusing",
        "external_charge_port", "power_distribution", "dc_dc_conversion",
    }
    for component in present:
        require(bom["components"][component]["physical_state"] == "reported_present_unverified", f"{component}: reported-present state drift")
    for component in absent_or_unconfirmed:
        require(bom["components"][component]["physical_state"] in {"not_present", "not_confirmed"}, f"{component}: planned hardware was incorrectly presented as available")
    for component in safety_tbd:
        state = bom["components"][component]
        require(state["selection_state"] == "requirement_only", f"{component}: safety requirement was incorrectly frozen as a selection")
        require(state["physical_state"] == "not_confirmed", f"{component}: safety component presence requires evidence")

    require(bom["components"]["embedded_compute"]["model"] == "NVIDIA_Jetson_Orin_NX_16GB", "reported Jetson model drift")
    require(bom["components"]["manual_rc_system"]["transmitter"] == "FlySky_i6", "reported manual transmitter drift")
    require(bom["components"]["gnss_rtk"]["onboard_antenna_mount_count"] == 2 and interfaces["sensors"]["gnss_rtk"]["onboard_antenna_mount_count"] == 2, "two onboard GNSS antenna-mast positions must remain required")
    require(interfaces["mechanical_interfaces"]["lidar_camera_calibration_mast"] == "rigid_repeatable_common_datum_required", "LiDAR-camera mast requirement drift")
    require(interfaces["power"]["external_charge_port"] == "required_protected_polarized_model_TBD" and "disabled_during_charge" in interfaces["power"]["charge_drive_interlock"], "external charging/interlock requirement drift")

    required_docs = [
        "AGENTS.md", "AI_CONTEXT.md", "AI_AGENT_GUIDE.md", "AI_INSTRUCTIONS.md", "README.md", "PROJECT_STATUS.md",
        "docs/01_team/ONBOARDING_OGUZHAN.md", "docs/01_team/ONBOARDING_AI_PERCEPTION.md",
        "docs/01_team/ONBOARDING_ZEYNEP.md", "docs/01_team/ONBOARDING_MECHANICAL.md",
        "docs/01_team/ONBOARDING_ELECTRICAL_ELECTRONICS.md", "docs/01_team/ONBOARDING_ADVISOR.md",
        "people/mustafa_ilker_cinar/PROFILE.md", "people/nisa_koyak/PROFILE.md",
        "people/baran_azabagaoglu/PROFILE.md", "workspaces/ai_perception/CONTRACT_USAGE.md",
        "workspaces/rover_core/CONTRACT_USAGE.md", "workspaces/ground_station/CONTRACT_USAGE.md",
        "workspaces/mechanical/CONTRACT_USAGE.md", "workspaces/electrical_electronics/CONTRACT_USAGE.md",
    ]
    for relative in required_docs:
        text = (ROOT / relative).read_text(encoding="utf-8")
        require("CURRENT_HARDWARE_STATE.md" in text, f"{relative}: must point AI to current hardware truth")
        require("simulation" in text.casefold(), f"{relative}: must preserve simulation-primary workflow")

    current_state = (ROOT / "docs/03_hardware/CURRENT_HARDWARE_STATE.md").read_text(encoding="utf-8")
    for phrase in (
        "simulation_primary_physical_preintegration", "reported_present_unverified",
        "requirements/categories are not inventory", "oğuzhan", "iki onboard gnss/rtk", "dış şarj portu",
    ):
        require(phrase in current_state.casefold(), f"current state authority missing: {phrase}")

    print(f"validated partial physical platform: {len(present)} reported-present groups, {len(absent_or_unconfirmed)} planned/unconfirmed groups, {len(required_docs)} AI entry docs")


if __name__ == "__main__":
    main()
