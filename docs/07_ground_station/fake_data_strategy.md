# Fake Data Strategy

Fake data MUST use the exact Interface v1 MQTT topics, schema 1.0.0, mission states and coordinate semantics—not merely a similar format.

The authoritative design is [FAKE_ROVER_ARCHITECTURE.md](FAKE_ROVER_ARCHITECTURE.md). The separate `rover_mock` provider accepts commands and publishes canonical pose/status/battery/detections/mission messages. Frontend and backend use the same `RoverTransport` path for Fake, Gazebo and physical modes.

Required tests include valid fixtures, invalid schema/version, duplicate command, stale retained state, disconnect/reconnect, stop, return-home-without-home and provider replacement without UI changes.
