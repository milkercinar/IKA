"""Hardware delivery status for the operator (W06), read-only.

Source of truth is the repository's config/hardware/bom.yaml (owner: Oğuzhan,
rules in docs/03_hardware/CURRENT_HARDWARE_STATE.md). The Ground Station never
edits it and never guesses: a state it does not know is shown as "bilinmiyor",
and a TBD model stays "TBD".

Every component falls into one of four groups (deadline plan W06:
"gelecek / gelmedi / ölçüldü" shown separately):

  olculdu   physical_state verified                   -> label, model and condition checked
  geldi     received or reported_present_unverified  -> physically here, not yet measured
  gelecek   ordered (or selected for purchase)        -> on the way, not here yet
  gelmedi   requirement_only / candidate / not_present / not_confirmed
  bilinmiyor  any other value (shown, not guessed)

Delivery state is NOT what the screen shows: until the rover reports
runtime_mode "real", every number on screen comes from Fake Rover / Gazebo.
"""

from __future__ import annotations

from pathlib import Path

import yaml

BOM_PATH = Path("config/hardware/bom.yaml")

GROUPS = {
    "olculdu": "Ölçüldü",
    "geldi": "Geldi, ölçülmedi",
    "gelecek": "Gelecek",
    "gelmedi": "Gelmedi",
    "bilinmiyor": "Bilinmiyor",
}
GROUP_ORDER = list(GROUPS)

# physical_state first; selection_state only decides between "gelecek" and "gelmedi".
PHYSICAL_GROUP = {
    "verified": "olculdu",
    "received": "geldi",
    "reported_present_unverified": "geldi",
    "ordered": "gelecek",
    "not_present": "gelmedi",
    "not_confirmed": "gelmedi",
}
SELECTION_GROUP = {
    "ordered": "gelecek",
    "selected": "gelecek",
    "candidate": "gelmedi",
    "requirement_only": "gelmedi",
}

STATE_TEXT = {
    "verified": "doğrulandı",
    "received": "teslim alındı",
    "reported_present_unverified": "var (bildirildi, doğrulanmadı)",
    "ordered": "sipariş edildi",
    "not_present": "yok",
    "not_confirmed": "teyit edilmedi",
    "selected": "seçildi",
    "candidate": "aday",
    "requirement_only": "yalnızca gereksinim",
    "existing_platform_pending_identification": "mevcut, kimliği belirlenecek",
    "existing_platform_pending_verification": "mevcut, doğrulanacak",
    "existing_stock_unassigned": "stokta, görevi yok",
}

# Turkish names; a key that is not listed is shown as it is.
NAMES = {
    "tracked_chassis": "Paletli şasi",
    "motors": "Motorlar",
    "encoders": "Enkoderler",
    "motor_drivers": "Motor sürücüleri",
    "battery": "Batarya",
    "bms": "BMS",
    "manual_rc_system": "Manuel kumanda (RC)",
    "emergency_stop": "Acil stop (E-stop)",
    "main_key_switch": "Ana anahtar",
    "main_contactor": "Ana kontaktör",
    "main_and_branch_fusing": "Sigortalar",
    "external_charge_port": "Dış şarj portu",
    "power_distribution": "Güç dağıtımı",
    "dc_dc_conversion": "DC-DC dönüştürücü",
    "embedded_compute": "Gömülü bilgisayar",
    "microcontrollers_and_small_components": "Mikrodenetleyiciler",
    "storage": "Depolama",
    "lidar_4d_3d": "LiDAR",
    "ground_detector": "Zemin dedektörü",
    "imu": "IMU",
    "gnss_rtk": "GNSS / RTK",
    "camera_rgb_set": "RGB kameralar",
    "field_network": "Saha ağı",
}

# Where this hardware's data appears on the Ground Station today (all simulated).
SCREEN_SOURCE = {
    "battery": "Batarya kutusu (Fake Rover / Gazebo)",
    "lidar_4d_3d": "3B bulut (AI örneği / Gazebo)",
    "camera_rgb_set": "Tespit paneli (kayıttan / Fake)",
    "ground_detector": "Şüpheli noktalar (Fake senaryo)",
    "gnss_rtk": "RTK bilinmiyor (şemada fix alanı yok)",
    "imu": "Yön kutusu (Fake Rover / Gazebo)",
    "encoders": "Hız kutusu (Fake Rover / Gazebo)",
}


def group_of(physical: str | None, selection: str | None) -> str:
    if physical in PHYSICAL_GROUP:
        group = PHYSICAL_GROUP[physical]
        # "not here" + "ordered/selected" means it is on the way.
        if group == "gelmedi" and selection in SELECTION_GROUP:
            return SELECTION_GROUP[selection]
        return group
    if physical is None and selection in SELECTION_GROUP:
        return SELECTION_GROUP[selection]
    return "bilinmiyor"


def component_view(key: str, item: dict) -> dict:
    physical = item.get("physical_state")
    selection = item.get("selection_state")
    model = item.get("model")
    group = group_of(physical, selection)
    return {
        "key": key,
        "name": NAMES.get(key, key),
        "group": group,
        "group_label": GROUPS[group],
        "physical_state": physical,
        "physical_text": STATE_TEXT.get(physical, physical or "yazılmamış"),
        "selection_state": selection,
        "selection_text": STATE_TEXT.get(selection, selection or "yazılmamış"),
        "model": str(model) if model not in (None, "") else "TBD",
        "screen_source": SCREEN_SOURCE.get(key),
    }


def hardware_status(repo_root: Path) -> dict:
    """The whole panel: components sorted by group, counts per group, file info."""
    path = repo_root / BOM_PATH
    try:
        bom = yaml.safe_load(path.read_text()) or {}
    except (OSError, yaml.YAMLError) as exc:
        return {"available": False, "source": str(BOM_PATH), "error": type(exc).__name__,
                "groups": GROUPS, "counts": {}, "components": []}
    raw = bom.get("components") or {}
    items = [component_view(k, v) for k, v in raw.items() if isinstance(v, dict)]
    items.sort(key=lambda c: GROUP_ORDER.index(c["group"]))
    counts = {g: sum(1 for c in items if c["group"] == g) for g in GROUP_ORDER}
    return {
        "available": True,
        "source": str(BOM_PATH),
        "status_date": bom.get("status_date"),
        "operating_mode": bom.get("current_operating_mode"),
        "groups": GROUPS,
        "counts": counts,
        "components": items,
    }
