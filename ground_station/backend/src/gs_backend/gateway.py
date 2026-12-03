"""Which Rover Gateway this backend talks to, and the physical motion lock (W10).

Moving from Fake Rover to Gazebo to the physical rover only changes the
address (see config.py, GS_GATEWAY=<name> -> ground_station/gateways/<name>.env).
The routes, the MQTT contract and the screen stay the same.

This module answers two small questions:

1. gateway_info(): "where are we connected?" for the Settings page and the top
   bar: endpoint name, broker host:port, TLS on/off, login used yes/no, video
   address. Never the password.

2. motion_block(): the Ground Station side of the repository rule "physical
   motion stays blocked until the electrical/vehicle safety acceptance".
   A motion command (navigate, survey_area, return_home; also an approved
   draft of one) is refused with 409 PHYSICAL_MOTION_BLOCKED when either
   - the endpoint is a physical one (its name starts with "physical"), or
   - the rover itself reports runtime_mode "real" (whatever the name says),
   unless GS_PHYSICAL_MOTION=allowed is set after the acceptance.
   Stop is never blocked: stopping must always be possible.
   The rover side has its own gates; this lock is an extra one, not a replacement.
"""

from __future__ import annotations

from .config import Settings

# Endpoint name prefix -> the runtime_mode that rover should report in telemetry/status.
EXPECTED_MODE = {"fake": "fake", "gazebo": "gazebo", "physical": "real"}
MOTION_COMMANDS = ("command_navigate", "command_survey_area", "command_return_home")


def endpoint_kind(name: str) -> str:
    """fake / gazebo / physical / custom ("" = no endpoint file, only .env)."""
    if not name:
        return "env"
    for prefix in EXPECTED_MODE:
        if name == prefix or name.startswith(prefix + "-") or name.startswith(prefix + "_"):
            return prefix
    return "custom"


def is_physical(settings: Settings, runtime_mode: str | None) -> bool:
    return endpoint_kind(settings.gateway) == "physical" or runtime_mode == "real"


def motion_block(settings: Settings, key: str, runtime_mode: str | None) -> str | None:
    """Reason text if this command must not leave the Ground Station, else None."""
    if key not in MOTION_COMMANDS or settings.physical_motion_allowed:
        return None
    if not is_physical(settings, runtime_mode):
        return None
    if runtime_mode == "real" and endpoint_kind(settings.gateway) != "physical":
        why = "rover kendini fiziksel (runtime_mode real) bildiriyor"
    else:
        why = f"Gateway '{settings.gateway}' fiziksel bir rover"
    return (
        f"Fiziksel hareket kilitli: {why}. Elektrik/araç güvenlik kabulü bitmeden hareket komutu gönderilmez; "
        "Dur her zaman çalışır."
    )


def mode_mismatch(settings: Settings, runtime_mode: str | None) -> str | None:
    """A short warning when the rover's own runtime_mode does not fit the endpoint name."""
    kind = endpoint_kind(settings.gateway)
    expected = EXPECTED_MODE.get(kind)
    if not expected or not runtime_mode or runtime_mode == expected:
        return None
    return f"Gateway adı '{settings.gateway}' ama rover runtime_mode '{runtime_mode}' bildiriyor"


def gateway_info(settings: Settings, runtime_mode: str | None, broker_connected: bool) -> dict:
    kind = endpoint_kind(settings.gateway)
    physical = is_physical(settings, runtime_mode)
    return {
        "name": settings.gateway or "env",
        "kind": kind,
        # Relative so the screen does not show the user's home folder.
        "file": str(settings.gateway_file.relative_to(settings.repo_root)) if settings.gateway_file else ".env",
        "rover_id": settings.rover_id,
        "mqtt": {
            "host": settings.mqtt_host,
            "port": settings.mqtt_port,
            "tls": settings.mqtt_tls,
            "tls_verify_host": settings.mqtt_tls and not settings.mqtt_tls_insecure,
            "login": bool(settings.mqtt_username),  # never the name or password itself
            "connected": broker_connected,
        },
        "video": {"transport": settings.video_transport, "url": settings.video_url},
        "rover_runtime_mode": runtime_mode,
        "expected_runtime_mode": EXPECTED_MODE.get(kind),
        "mismatch": mode_mismatch(settings, runtime_mode),
        "physical": physical,
        "physical_motion": "n/a" if not physical else ("allowed" if settings.physical_motion_allowed else "blocked"),
    }
