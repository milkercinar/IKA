"""ROS 2 messages -> MQTT telemetry `data` objects (pure functions, no I/O).

Mapping rules (Gateway telemetry slice, 2026-11-08):
- pose: `/localization/pose` (frame `map`) -> `local_map` pose; speed is the
  planar speed of `/localization/odometry` (base_link twist). WGS84 stays off
  (Interface v1 pose policy).
- status: `/vehicle/status` (rover_vehicle) -> operating_state/health. There is
  no autonomy executor yet, so any motion is operator motion ("manual"); a
  stopped command watchdog is "idle"; the LiDAR freshness interlock (R7) is
  "stopped"; an adapter ERROR or missing inputs are "fault".
- battery: `/vehicle/battery` -> percentage 0-100, NaN -> null.
Fault codes are Gateway-defined strings (the schema allows any string; no
registry exists yet): LIDAR_STALE, VEHICLE_ERROR, VEHICLE_STATUS_STALE,
LOCALIZATION_STALE, LOW_BATTERY, OBSTACLE_AHEAD (rover_vehicle front gate),
REVERSE_BLOCKED / TURN_BLOCKED (rover_vehicle map gate: mapped obstacle or
unobserved ground behind / in the turning sweep).
"""

from __future__ import annotations

import math

from diagnostic_msgs.msg import DiagnosticStatus
from sensor_msgs.msg import BatteryState

LOW_BATTERY_PCT = 20.0  # same threshold as the Fake Rover


def yaw_from_quaternion(q) -> float:
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def _round(value: float, digits: int) -> float:
    return round(value, digits) + 0.0  # + 0.0 turns -0.0 into 0.0


def pose_data(pose_msg, speed_mps: float) -> dict:
    """`/localization/pose` (PoseWithCovarianceStamped in `map`) -> telemetry_pose data."""
    if pose_msg.header.frame_id != "map":
        raise ValueError(f"/localization/pose frame is '{pose_msg.header.frame_id}', expected 'map'")
    p = pose_msg.pose.pose
    return {
        "coordinate_system": "local_map",
        "frame_id": "map",
        "pose": {
            "x_m": _round(p.position.x, 3),
            "y_m": _round(p.position.y, 3),
            "z_m": _round(p.position.z, 3),
            "yaw_rad": _round(yaw_from_quaternion(p.orientation), 4),
        },
        "linear_speed_mps": _round(abs(speed_mps), 3),
        "mission_id": None,  # no Gateway mission executor in this slice
    }


def planar_speed(odometry_msg) -> float:
    twist = odometry_msg.twist.twist.linear
    return math.hypot(twist.x, twist.y)


def _level(value) -> int:
    """DiagnosticStatus level is a ROS `byte` (Python bytes in Humble)."""
    return int.from_bytes(value, "little") if isinstance(value, (bytes, bytearray)) else int(value)


def status_data(vehicle_status, vehicle_status_fresh: bool, pose_fresh: bool, battery_pct, runtime_mode: str) -> dict:
    """`/vehicle/status` (DiagnosticArray from rover_vehicle) + input freshness -> telemetry_status data."""
    faults: list[str] = []
    operating_state, health = "idle", "ok"
    entry = vehicle_status.status[0] if vehicle_status is not None and vehicle_status.status else None
    if entry is None or not vehicle_status_fresh:
        operating_state, health = "fault", "error"
        faults.append("VEHICLE_STATUS_STALE")
    else:
        values = {kv.key: kv.value for kv in entry.values}
        if _level(entry.level) >= _level(DiagnosticStatus.ERROR):
            operating_state, health = "fault", "error"
            faults.append("VEHICLE_ERROR")
        elif values.get("lidar_interlock_stopped") == "True":
            operating_state, health = "stopped", "warning"
            faults.append("LIDAR_STALE")
        elif values.get("watchdog_stopped") == "True":
            operating_state = "idle"
        else:
            operating_state = "manual"
        # R8 gates in rover_vehicle: each blocks one motion, the others stay allowed.
        for key, code in (("front_obstacle_blocked", "OBSTACLE_AHEAD"),
                          ("reverse_map_blocked", "REVERSE_BLOCKED"),
                          ("turn_map_blocked", "TURN_BLOCKED")):
            if values.get(key) == "True":
                faults.append(code)
                if health == "ok":
                    health = "warning"
    if not pose_fresh:
        faults.append("LOCALIZATION_STALE")
        if health == "ok":
            health = "warning"
    if battery_pct is not None and battery_pct < LOW_BATTERY_PCT:
        faults.append("LOW_BATTERY")
        if health == "ok":
            health = "warning"
    return {
        "operating_state": operating_state,
        "health": health,
        "runtime_mode": runtime_mode,
        "fault_codes": faults,
    }


def _number_or_none(value: float):
    return None if value is None or math.isnan(value) else round(float(value), 3)


def battery_data(battery_msg) -> dict:
    """`/vehicle/battery` (sensor_msgs/BatteryState, percentage 0-1) -> telemetry_battery data."""
    if math.isnan(battery_msg.percentage):
        raise ValueError("battery percentage unknown")
    voltage = _number_or_none(battery_msg.voltage)
    return {
        "percentage": round(min(max(battery_msg.percentage * 100.0, 0.0), 100.0), 1),
        "voltage_v": voltage if voltage is None or voltage >= 0 else None,
        "current_a": _number_or_none(battery_msg.current),
        "charging": battery_msg.power_supply_status == BatteryState.POWER_SUPPLY_STATUS_CHARGING,
    }
