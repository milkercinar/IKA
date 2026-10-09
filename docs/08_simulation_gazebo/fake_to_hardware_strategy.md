# Fake -> Gazebo -> Physical Strategy

Provider implementations change; contracts do not.

| Mode | Internal implementation | Required outward boundary |
| --- | --- | --- |
| Fake | separate `rover_mock` MQTT client | exact `mqtt_contract.yaml` topics/schemas |
| Gazebo | Fortress plugins + ROS adapters + `rover_gateway` | same topics/schemas |
| Physical | hardware drivers + ROS adapters + `rover_gateway` | same topics/schemas |

All modes use the same mission states, local/WGS84 meanings, dedupe and stale-state handling. ROS topic/type/frame/QoS parity applies between Gazebo and physical drivers; Gateway MQTT parity applies to all three.

Provider switch acceptance is defined in `docs/07_ground_station/FAKE_ROVER_ARCHITECTURE.md`: no Ground Station route, domain model, schema or UI business-logic change may be required.

Gazebo-to-physical acceptance additionally records BOM revision, Ahmet's CAD/as-built revision, Xacro/simulation revision and fidelity level. Equal contracts are mandatory; equal physical behavior is a measured hypothesis, not assumed from CAD appearance.
