# rover_ground_anomaly

Ground-detector reading filtering and spatial-temporal anomaly clustering package (AI / Perception — Hat B, Baran Azabağaoğlu).

Separated from `rover_perception` so visual detection/colorization (`ika-dev-ai`) stays free of `rover_interfaces` while ground anomaly clustering builds cleanly in the ROS/sim container alongside `rover_interfaces` and `rover_hazard`.

## Contract

- **Input:** `/sensors/ground_detector/reading` (`rover_interfaces/msg/GroundDetectorReading`, QoS `sensor_stream`, frame `ground_detector_link`)
- **Output:** `/perception/ground_anomalies` (`rover_interfaces/msg/GroundAnomalyArray`, QoS `state_reliable`, frame `map`)
- **Safety Invariant:** All outputs represent `suspected_hazard` indications only; never declares ground safe/cleared and never publishes `/cmd_vel`.

## Launch

```bash
ros2 launch rover_ground_anomaly ground_anomalies.launch.py use_sim_time:=true
```
