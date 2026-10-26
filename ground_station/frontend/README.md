# Frontend implementation home

Zeynep's React/equivalent UI goes here when its own task is opened. It talks to the FastAPI backend through its agreed HTTP/WebSocket interface, never directly to ROS/DDS or the Fake Rover process. Provider mode may be displayed but does not select separate schemas or UI business paths.

Planned views: 2D local map and explicitly separate GNSS/WGS84 position; 3D/colourized map; target and local-map survey polygon selection; traversability, survey evidence, suspected-hazard and candidate-route layers; mission/telemetry/detection/video/log views. `scanned_no_indication` must not be shown as safe/cleared. Video and full point clouds do not use MQTT payloads.

This folder is a boundary marker, not a running UI. The frontend implementation task will select the framework/package manager, commit its package manifest and matching lockfile, and record tested browser behaviour.
