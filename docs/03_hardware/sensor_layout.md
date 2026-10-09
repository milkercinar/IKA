# Sensor Layout

Status: Current boundary fixed; physical dimensions/transforms TBD.

## Current Sensors

- One 4D/3D point-cloud LiDAR.
- One front RGB camera.
- IMU.
- GNSS/RTK antenna/receiver.
- Wheel/track encoders.

LiDAR should preserve useful field of view; front camera supports perception and optional later LiDAR colorization; GNSS antenna avoids obstruction/interference; IMU alignment/vibration isolation and encoder integrity must be measured.

No surround/360/top camera is part of current architecture. Exact mounts and transforms require selected model datasheets, Ahmet Bağcı liderliğindeki canonical CAD, as-built hardware measurements and calibration; do not guess. Hardware selection package is handed to Mechanical first, then approved CAD transforms are handed to Rover Core for Xacro/Gazebo implementation.
