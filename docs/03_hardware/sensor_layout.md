# Sensor Layout

Status: Current boundary fixed; physical dimensions/transforms TBD.

## Current Sensors

- One 4D/3D point-cloud LiDAR.
- One front RGB camera.
- IMU.
- GNSS/RTK antenna/receiver.
- Wheel/track encoders.
- One logical front ground-detector head for the v1 simulation/contract; exact physical count and model TBD.

LiDAR should preserve useful field of view; front camera supports perception and optional later LiDAR colorization; GNSS antenna avoids obstruction/interference; IMU alignment/vibration isolation and encoder integrity must be measured. The ground-detector mount must support validated head-to-ground geometry, cable protection and swept-path coverage. One accessible head is evaluated first; multiple heads require evidence and ADR.

No surround/360/top camera is part of current architecture. Exact mounts and transforms require selected model datasheets, Ahmet Bağcı liderliğindeki canonical CAD, as-built hardware measurements and calibration; do not guess. Hardware selection package is handed to Mechanical first, then approved CAD transforms are handed to Rover Core for Xacro/Gazebo implementation.
