# RGB–LiDAR Fusion — Optional Advanced Extension

Status: stretch goal after all core objectives.

## Scope

One front RGB camera and one 4D/3D LiDAR. The system does not require 360° coverage. Points outside the camera frustum or occluded may remain uncolored.

## Pipeline

1. Calibrate camera intrinsics/distortion.
2. Measure LiDAR-to-camera extrinsics.
3. Synchronize timestamps.
4. Transform LiDAR XYZ into camera frame.
5. Project valid visible points onto image pixels.
6. Sample RGB and attach it to point fields.
7. Publish `/perception/lidar/colorized_points`; optionally visualize in Ground Station.
8. Consider semantic enrichment only after geometric/color correctness.

## Files

- `config/calibration/camera_front_intrinsics.yaml`
- `config/calibration/lidar_camera_extrinsics.yaml`

Values remain TBD until hardware and calibration data exist. Simulation transforms are not physical calibration.

## Synchronization

ROS `message_filters` ApproximateTime may be evaluated; hardware sync may be preferred if available. Neither is frozen before sensor models and timestamp behavior are known.

## Evaluation

Use `EXP_FUSION_###`: reprojection error, timing offset, visible-point coverage, occlusion/color consistency and repeatability. This feature must not delay core navigation/perception/Ground Station delivery.

