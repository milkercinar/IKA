"""Backend settings: which rover and which MQTT broker.

Values come from the repository's `.env` (copied from
compatibility/env/<person>.env.example). Real environment variables win.

There is deliberately no "provider" switch here: Fake Rover, Gazebo Gateway
and a future Physical Gateway all speak the same MQTT contract, so moving
between them only changes MQTT_HOST/MQTT_PORT (or which process runs).

W10, Gateway endpoints: GS_GATEWAY=<name> picks a small endpoint file
ground_station/gateways/<name>.env (fake, gazebo, physical, ...). It holds
only the address part: MQTT host/port, optional user/password, optional TLS,
the video address and, if the rover uses another id, ROVER_ID. Order, strongest
first: real environment variables > the endpoint file > the repository .env.
Nothing else changes between endpoints: same routes, same contract, same
screen. See gateway.py for the checks and the physical motion lock.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def find_repo_root(start: Path | None = None) -> Path:
    """Walk up until the directory that contains compatibility/mqtt_contract.yaml."""
    here = (start or Path(__file__)).resolve()
    for candidate in [here, *here.parents]:
        if (candidate / "compatibility" / "mqtt_contract.yaml").is_file():
            return candidate
    raise SystemExit("Repository root not found (compatibility/mqtt_contract.yaml missing).")


def read_env_file(path: Path) -> dict[str, str]:
    """Read KEY=VALUE lines; blank lines and # comments are skipped."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


DEFAULT_CLOUD_DIR = Path("ai/samples/ground_station_v0.1")
# Event log file (one JSON line per event). logs/ is in .gitignore, so it is never committed.
DEFAULT_EVENT_LOG = Path("ground_station/backend/logs/events.jsonl")
# Mission database (GS-MISSION-DB-001), next to the event log; logs/ and *.sqlite3 are never committed.
DEFAULT_DATABASE = Path("ground_station/backend/logs/missions.sqlite3")
# Where the browser plays the front camera when VIDEO_TRANSPORT=webrtc (MediaMTX on this computer).
DEFAULT_VIDEO_URL = "http://127.0.0.1:8889/front/whep"
# W10: endpoint files live here; GS_GATEWAY=<name> reads <name>.env.
GATEWAYS_DIR = Path("ground_station/gateways")
# The only keys an endpoint file may set (an address, never identity or behaviour).
GATEWAY_KEYS = (
    "ROVER_ID", "MQTT_HOST", "MQTT_PORT", "MQTT_USERNAME", "MQTT_PASSWORD",
    "MQTT_TLS", "MQTT_CA_FILE", "MQTT_TLS_INSECURE", "VIDEO_TRANSPORT", "GS_VIDEO_URL",
)


class ConfigError(SystemExit):
    """Settings cannot be used; the message says what to fix (Turkish, for the operator)."""


@dataclass(frozen=True)
class Settings:
    repo_root: Path
    rover_id: str
    mqtt_host: str
    mqtt_port: int
    mqtt_username: str | None = None
    mqtt_password: str | None = None
    http_host: str = "127.0.0.1"
    http_port: int = 8000
    # Folder with the colored 3D cloud (.ply) files the 3D view may load.
    # Until the 3D transport is decided (TBD) this is the AI team's shared sample.
    cloud_dir: Path | None = None
    # Where the event log is appended; None = memory only (tests).
    event_log: Path | None = None
    # Mission database (SQLite file, store.py); None = memory only (tests, GS_DB=off).
    database: Path | None = None
    # Front-camera video (W08): VIDEO_TRANSPORT from .env ("TBD" = no video yet)
    # and the WebRTC (WHEP) address the browser plays. The backend never relays video.
    video_transport: str = "TBD"
    video_url: str = DEFAULT_VIDEO_URL
    # W10 Gateway endpoint: which endpoint file was used ("" = only .env, as before).
    gateway: str = ""
    gateway_file: Path | None = None
    # Optional TLS to the broker (broker auth/TLS is TBD for the team; configured, not hardcoded).
    mqtt_tls: bool = False
    mqtt_ca_file: Path | None = None
    mqtt_tls_insecure: bool = False  # skip the host name check (only for a self-signed lab broker)
    # GS-side physical motion lock: motion commands to a physical rover stay blocked
    # until the electrical/vehicle safety acceptance; then GS_PHYSICAL_MOTION=allowed.
    physical_motion_allowed: bool = False
    # H2: a mission command with no mission_status after this many seconds gets the
    # "no answer" warning. GS_NO_ANSWER_S; 10 s suits Fake, Gazebo may need longer.
    no_answer_after_s: float = 10.0


NO_ANSWER_RANGE_S = (3, 120)
LOOPBACK_HOSTS = ("127.0.0.1", "localhost", "::1")


def is_loopback(host: str) -> bool:
    return host in LOOPBACK_HOSTS or host.startswith("127.")


def no_answer_value(text: str | None) -> float:
    """GS_NO_ANSWER_S: seconds, 3-120; empty = 10."""
    if not text:
        return 10.0
    try:
        value = float(text.replace(",", "."))
    except ValueError:
        raise ConfigError(f"GS_NO_ANSWER_S='{text}' bir sayı değil (saniye, ör. 20).") from None
    low, high = NO_ANSWER_RANGE_S
    if not low <= value <= high:
        raise ConfigError(f"GS_NO_ANSWER_S={text} {low}-{high} sn arasında olmalı.")
    return value


def http_host_value(host: str, real: dict[str, str]) -> str:
    """H4: there is no login on the HTTP/WebSocket side yet, so anyone who reaches the port
    can send motion commands. Listening on anything but this computer needs an explicit
    GS_HTTP_REMOTE=allowed in the shell (never from .env, like GS_PHYSICAL_MOTION)."""
    if is_loopback(host):
        return host
    if (real.get("GS_HTTP_REMOTE") or "").strip().lower() == "allowed":
        return host
    raise ConfigError(
        f"GS_HTTP_HOST={host}: backend'de giriş/yetki yok; bu adreste dinlerse ağdaki herkes komut gönderebilir. "
        "Yalnız bu bilgisayar için GS_HTTP_HOST'u sil (127.0.0.1). Bilerek açmak için kabukta "
        "GS_HTTP_REMOTE=allowed ver (dosyaya yazılmaz) ve ağın kapalı olduğundan emin ol."
    )


TRUE_WORDS = ("1", "true", "yes", "on", "evet")


def is_true(value: str | None) -> bool:
    return (value or "").strip().lower() in TRUE_WORDS


def gateway_file(root: Path, name: str) -> Path:
    """ground_station/gateways/<name>.env; the name is a plain word, never a path."""
    if not name.replace("-", "").replace("_", "").isalnum():
        raise ConfigError(f"GS_GATEWAY='{name}' geçersiz: yalnız harf, rakam, - ve _ kullanılır (ör. fake, gazebo, physical).")
    return root / GATEWAYS_DIR / f"{name}.env"


def read_gateway(root: Path, name: str) -> tuple[Path, dict[str, str]]:
    path = gateway_file(root, name)
    if not path.is_file():
        example = path.with_name(path.name + ".example")
        hint = f" Önce örneği kopyala: cp {example.relative_to(root)} {path.relative_to(root)}" if example.is_file() else ""
        raise ConfigError(f"Gateway dosyası yok: {path.relative_to(root)}.{hint}")
    values = read_env_file(path)
    unknown = sorted(set(values) - set(GATEWAY_KEYS))
    if unknown:
        raise ConfigError(
            f"{path.relative_to(root)} içinde izin verilmeyen anahtar: {', '.join(unknown)}. "
            f"Gateway dosyası yalnız adres taşır: {', '.join(GATEWAY_KEYS)}"
        )
    return path, values


def port_value(text: str | None, default: int, key: str) -> int:
    try:
        port = int(text) if text else default
    except ValueError:
        raise ConfigError(f"{key}='{text}' bir sayı değil.") from None
    if not 1 <= port <= 65535:
        raise ConfigError(f"{key}={port} geçerli bir port değil (1-65535).")
    return port


def load_settings(repo_root: Path | None = None) -> Settings:
    root = repo_root or find_repo_root()
    env = read_env_file(root / ".env")
    real = {k: v for k, v in os.environ.items() if k.startswith(("ROVER_", "MQTT_", "GS_", "VIDEO_"))}
    gateway = (real.get("GS_GATEWAY") or env.get("GS_GATEWAY") or "").strip()
    path, values = None, {}
    if gateway:
        path, values = read_gateway(root, gateway)
        # The endpoint file describes the whole address: .env's generic broker/video values
        # (e.g. MQTT_HOST=localhost, MQTT_PORT=1883) must not leak into another Gateway.
        env = {k: v for k, v in env.items() if not k.startswith(("MQTT_", "VIDEO_", "GS_VIDEO_"))}
        env.update(values)
    env.update(real)

    rover_id = env.get("ROVER_ID")
    if not rover_id:
        raise ConfigError("ROVER_ID is missing. Copy your .env template first.")
    host = (env.get("MQTT_HOST") or "").strip()
    if gateway and not host:
        # Never guess an address: an empty host in an endpoint file means "not known yet".
        raise ConfigError(
            f"{path.relative_to(root)} içinde MQTT_HOST boş: bu Gateway'in adresi henüz belli değil (TBD). "
            "Adres Rover Core'dan (Oğuzhan) gelince dosyaya yaz."
        )
    tls = is_true(env.get("MQTT_TLS"))
    ca = Path(env["MQTT_CA_FILE"]).expanduser() if env.get("MQTT_CA_FILE") else None
    if ca is not None and not ca.is_absolute():
        ca = root / ca
    if ca is not None and not ca.is_file():
        raise ConfigError(f"MQTT_CA_FILE bulunamadı: {ca}")
    return Settings(
        repo_root=root,
        rover_id=rover_id,
        mqtt_host=host or "127.0.0.1",
        mqtt_port=port_value(env.get("MQTT_PORT"), 8883 if tls else 1883, "MQTT_PORT"),
        mqtt_username=env.get("MQTT_USERNAME") or None,
        mqtt_password=env.get("MQTT_PASSWORD") or None,
        http_host=http_host_value((env.get("GS_HTTP_HOST") or "127.0.0.1").strip(), real),
        http_port=int(env.get("GS_HTTP_PORT") or 8000),
        cloud_dir=Path(env["GS_CLOUD_DIR"]) if env.get("GS_CLOUD_DIR") else root / DEFAULT_CLOUD_DIR,
        event_log=event_log_path(root, env.get("GS_EVENT_LOG")),
        database=database_path(root, env.get("GS_DB")),
        video_transport=env.get("VIDEO_TRANSPORT") or "TBD",
        video_url=env.get("GS_VIDEO_URL") or DEFAULT_VIDEO_URL,
        gateway=gateway,
        gateway_file=path,
        mqtt_tls=tls,
        mqtt_ca_file=ca,
        mqtt_tls_insecure=is_true(env.get("MQTT_TLS_INSECURE")),
        # Only from the shell, on purpose: a value left in .env would silently unlock motion.
        physical_motion_allowed=(real.get("GS_PHYSICAL_MOTION") or "").strip().lower() == "allowed",
        no_answer_after_s=no_answer_value(env.get("GS_NO_ANSWER_S")),
    )


def event_log_path(root: Path, value: str | None) -> Path | None:
    """GS_EVENT_LOG: empty = default file, "off" = memory only, otherwise a path."""
    if not value:
        return root / DEFAULT_EVENT_LOG
    if value.lower() == "off":
        return None
    return Path(value).expanduser()


def database_path(root: Path, value: str | None) -> Path | None:
    """GS_DB: empty = default file, "off" = memory only, otherwise a path."""
    if not value:
        return root / DEFAULT_DATABASE
    if value.lower() == "off":
        return None
    path = Path(value).expanduser()
    return path if path.is_absolute() else root / path
