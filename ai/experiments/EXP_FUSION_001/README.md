# EXP_FUSION_001 — Minimum front-camera RGB–LiDAR colorization in simulation

## Deney Başlığı

`/perception/lidar/colorized_points` from the front camera and the 3D LiDAR in Gazebo (MVP I6, task `AI-COLORIZE-001`). The measurements are timing offset, coverage, reprojection with a known reference target, and sensitivity to extrinsic error.

## Hipotez / Soru

1. With simulation TF and `camera_info`, do coloured LiDAR points land on the right image pixels?
2. How much of a scan can the single front camera colour?
3. How large are image/scan time offsets, and how often does the explicit "no image within 50 ms" policy drop a scan?
4. How quickly does colour quality degrade with an extrinsic error? This tells what physical calibration must achieve.

No acceptance threshold was set beforehand; these are reported observations. The I6 acceptance criteria are qualitative: the contract is respected, the invalid-input policy holds, and the metrics are reported.

## Ortam

- Experiment ID: `EXP_FUSION_001`, 2026-11-07. Owner Mustafa İlker Çınar; executed by ekip.
- Mode: Gazebo. `ros2 launch rover_bringup sim.launch.py headless:=true` (canonical world, GLIM `map → odom`, rover static at spawn) runs in `ika-dev-sim` `sha256:50cc5dcf9667…`. `ros2 launch rover_perception colorized_points.launch.py use_sim_time:=true` runs in `ika-dev-ai` `sha256:78d93752f309…`.
- Git: branch `feature/ai-i6-colorized-points` on `origin/develop` `930d6e1`. Node and evaluator code as committed with this record.
- Simulated sensors (simulation-only values, not calibration):
  - Camera: 1280×720, 90° HFOV, 15 Hz.
  - LiDAR: Airy-96 candidate model at 10 Hz (measured 9.2 Hz). It is mounted with a 90° pitch on the simulated mast (`sandbox_dimensions.yaml`).
  - The extrinsics are the URDF/TF of the simulation.
- Reference target: a test-only static red box, 1 × 1 × 1 m with collision. It was spawned through the world `create` service at world (4, 0, 0.5), which is base_link (4, 0, 0.38). The world file was not changed.
- Hardware: none (laptop, CPU numpy). No physical camera, LiDAR or calibration exists.

## Prosedür

1. Live node: published topic/QoS/fields checked with `ros2 topic info -v` and `ros2 topic echo --once`. Per-reason counters are taken from the node log (≈ 10 min run).
2. A session-local recorder saved 42 scans. Each scan has its nearest image, `camera_info` and the transforms the node uses. Transform chain: lidar → camera via `map` at the image time; lidar → `map`; lidar → `base_link`. The recordings are under `${IKA_DATA_ROOT}/experiments/EXP_FUSION_001/recordings/` (not in Git).
3. Offline evaluation ([eval_colorization.py](../../eval/eval_colorization.py)) uses the same `colorize()` as the node:

```bash
python3 ai/eval/eval_colorization.py /data/ika/experiments/EXP_FUSION_001/recordings --experiment EXP_FUSION_001 \
  --out ai/experiments/EXP_FUSION_001/metrics_sim_static.json --target-center 4.0 0.0 0.38 --target-size 1 1 1
```

Target metrics:
- **Box points:** LiDAR returns within 5 cm of a side or top face; the ground band is excluded.
- **Surround points:** the other points, mostly ground, within 1 m of the box horizontally.
- **Recall:** the share of box points coloured red.
- **Bleed:** the share of surround points coloured red.
- **Pixel distance:** from each projected box point to the nearest red pixel. This is the reprojection-error proxy; it is 0 when the point lands on target.
- **Sensitivity:** the same metrics after adding a rotation about the camera y axis (yaw in the image) or a shift along camera x to the lidar → camera transform.

## Sonuç

**Contract (live).**
- One publisher, `perception_colorizer`. Type `sensor_msgs/msg/PointCloud2`, frame `map`, BEST_EFFORT / KEEP_LAST 5 (`sensor_stream`).
- Fields `x, y, z, rgb`, point_step 16.
- About 32,000 coloured points per published scan.
- Ctrl+C: "finished cleanly".

**Policy (live, about 10 min).**
- Of 4050 scans, 2992 were published (73.9 %).
- 1057 (26.1 %) were not published: no image within 50 ms.
- 1 was not published: no image yet at start.
- Processing: 148 ms per scan mean (CPU, with Gazebo on the same CPU), so the newest-scan slot handles about 7 scans/s of the 9.2 Hz input.
- In the 42 recorded scans the chosen image was on average 15.5 ms away (p95 28 ms, max 40 ms).

**Coverage (42 scans).**
- 59.8 % of all scan points are coloured.
- 98.2 % of the points that project inside the image survive the occlusion test.

**Reference target and sensitivity:**

| Added extrinsic error | Box recall (red) | Surround bleed (red) | Pixel distance mean / p95 / max |
| --- | --- | --- | --- |
| none (simulation TF) | **0.993** | 0.057 | 0.009 / 0 / 2 px |
| 0.5° yaw | 0.981 | 0.059 | 0.07 / 0 / 8 px |
| 1° yaw | 0.971 | 0.064 | 0.20 / 0 / 14 px |
| 2° yaw | 0.945 | 0.073 | 0.70 / 3 / 25 px |
| 2 cm shift | 0.984 | 0.058 | 0.05 / 0 / 7 px |
| 5 cm shift | 0.972 | 0.063 | 0.19 / 0 / 13 px |
| 10 cm shift | 0.946 | 0.068 | 0.65 / 2 / 25 px |

The full metrics are in [metrics_sim_static.json](metrics_sim_static.json). Example view: [colorized_scan_view.jpg](colorized_scan_view.jpg) (grey = full scan, colour = published points).

Interpretation:
- With the simulation's own TF and intrinsics the projection is pixel-exact (mean 0.009 px). This checks the pipeline: the TF chain through `map`, the optical-frame convention and the PointCloud2 packing. It is **not** evidence of physical calibration quality.
- Errors appear at object edges. At this 3.5 m range, 1° of rotation or 5 cm of translation costs about 3 % of the box points and up to about 14 px. A physical calibration should therefore aim well below 1° / 5 cm. The real targets and calibration method remain TBD with the hardware.
- The 5.7 % baseline bleed onto the surround is not caused by the TF; it also appears with zero error. It comes from:
  - points where the box meets the ground;
  - a few background points that project just above the box's top edge and pass the cell-based occlusion test (visible in the example view).

  This is a known limit of the simple occlusion test with sparse LiDAR points.

## Limitations / Threats to Validity

- Static rover, one reference box, one range (3.5 m face). The motion-compensated TF path (lidar(t_scan) → map → camera(t_image)) is implemented and unit-tested with static TF only. It was not measured while driving.
- Simulation intrinsics/extrinsics are exact by construction. Real lens distortion, rolling shutter, exposure and time synchronisation are absent.
- The 26 % of scans dropped by the 50 ms policy is specific to unsynchronised simulated sensors (15 Hz camera, about 9 Hz LiDAR). Hardware sync could change it.
- CPU processing (148 ms) is slower than the LiDAR rate. Skipped scans are dropped, not queued.
- One run. The recorder and probe scripts are session-local helpers; the evaluator and the node are in Git.
- One node crash (exit code 1) was seen in the first live run while a faulty recorder was running. It did not recur in two later runs of 150 s and about 10 min, and its traceback was not captured.

## Sonraki Aksiyon

- The Ground Station display path and the non-MQTT 3D transport depend on Zeynep and Oğuzhan (HANDOFF 2026-11-07, point fields).
- Measure while driving (moving rover) and with obstacles at several ranges.
- Physical calibration (intrinsics, extrinsics, time offset) once the camera and LiDAR are received (W12, gated by hardware).
