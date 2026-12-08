# RGB–LiDAR Fusion — Core Minimum and Advanced Extensions

Status: minimum front-camera colorized point cloud is core; multi-camera coverage/panorama is the 2026-11-04 TURAN product target but not yet an implemented or frozen interface. Hemisphere multi-camera design, literature review and plan (R17, Rover Core, owner decision 2026-11-28): [HEMISPHERE_RGB_COLORIZATION.md](HEMISPHERE_RGB_COLORIZATION.md). Semantic enrichment remains later research. [Sensor/GNSS product design](../03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md).

## Scope

The frozen minimum uses one front RGB camera and one 4D/3D LiDAR. The rigid common mast must preserve measurable/repeatable intrinsics/extrinsics. The system does not require 360° coverage. Points outside the camera frustum or occluded may remain uncolored. Physical provisions for extra cameras do not add ROS frames/topics without ADR.

## Pipeline

1. Calibrate camera intrinsics/distortion.
2. Measure LiDAR-to-camera extrinsics.
3. Synchronize timestamps.
4. Transform LiDAR XYZ into camera frame.
5. Project valid visible points onto image pixels.
6. Sample RGB and attach it to point fields.
7. Publish core `/perception/lidar/colorized_points`; expose it to the Ground Station through a non-MQTT 3D transport selected later.
8. Consider semantic enrichment or extra camera coverage only after geometric/color correctness.

## Files

- `config/calibration/camera_front_intrinsics.yaml`
- `config/calibration/lidar_camera_extrinsics.yaml`

Values remain TBD until hardware and calibration data exist. Simulation transforms are not physical calibration.

## Synchronization

ROS `message_filters` ApproximateTime may be evaluated; hardware sync may be preferred if available. Neither is frozen before sensor models and timestamp behavior are known.

## Evaluation

Use `EXP_FUSION_###`: reprojection error, timing offset, visible-point coverage, occlusion/color consistency and remove/reinstall repeatability. The minimum output is core, but advanced semantic/multi-camera work must not delay navigation/survey/Ground Station acceptance.

