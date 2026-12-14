#!/usr/bin/env bash
# R17 drive recording (simulation only): the full simulation with an extra camera rig, a test-only drive pattern,
# a recording of LiDAR + rig images + ground-truth pose, then the offline colored map (comp vs nocomp).
# Usage: r17_drive_run.sh OUT_DIR [LAYOUT=B_5_units]   (one Gazebo at a time; needs this worktree built)
set -u
OUT="$1"; LAYOUT="${2:-B_5_units}"
HERE="$(cd "$(dirname "$0")" && pwd)"
WT="$(cd "$HERE/../../../.." && pwd)"
mkdir -p "$OUT"
cd "$WT" || exit 1
set +u; source scripts/native_env.sh oguzhan > /dev/null 2>&1; set -u
# R17_RIG_ARGS: extra r17_rig_renders.py options (real camera sizes: "--scale 1.0 --face-px 1024 --rate 2")
python3 "$HERE/r17_rig_renders.py" "$LAYOUT" "$OUT/rig.yaml" ${R17_RIG_ARGS:-} || exit 1
# vehicle geometry for the body masks (default description: the camera sensors add no visuals)
xacro "$(ros2 pkg prefix rover_description)/share/rover_description/urdf/ika_rover.urdf.xacro" > "$OUT/robot.urdf" || exit 1
FIRST=$(python3 -c "import yaml,sys; print(yaml.safe_load(open(sys.argv[1]))['cameras'][0]['name'])" "$OUT/rig.yaml")
# R17_LAUNCH_ARGS: extra sim.launch.py arguments (another world / spawn pose: "world:=... x:=-40 y:=40")
ros2 launch rover_bringup sim.launch.py headless:=true camera_rig:="$OUT/rig.yaml" ${R17_LAUNCH_ARGS:-} > "$OUT/launch.log" 2>&1 &
LP=$!
ok=0
for i in $(seq 1 60); do
  sleep 3
  if timeout 5 ros2 topic echo --once --no-arr "/sim/r17/cam/$FIRST/image" sensor_msgs/msg/Image > /dev/null 2>&1 &&
     timeout 5 ros2 topic echo --once --no-arr /sensors/lidar/points sensor_msgs/msg/PointCloud2 > /dev/null 2>&1; then
    ok=1; break
  fi
done
echo "ready=$ok after $((i * 3)) s" | tee "$OUT/run.txt"
if [ $ok = 1 ]; then
  sleep "${R17_SETTLE:-15}"
  python3 "$HERE/r17_drive_record.py" "$OUT/rec" "$OUT/rig.yaml" 45 > "$OUT/record.log" 2>&1 &
  RP=$!
  sleep 5
  python3 "$HERE/r17_drive_cmd.py" > "$OUT/cmd.log" 2>&1
  wait $RP
  cat "$OUT/record.log" | tee -a "$OUT/run.txt"
fi
kill -INT $LP 2>/dev/null; sleep 8
pkill -INT -u "$USER" -f "[r]os2 launch rover_bringup sim.launch.py|[i]gn gazebo" ; sleep 4
pkill -KILL -u "$USER" -f "[i]gn gazebo|/opt/ros/humble/lib/|${WT}/ros2_ws/[i]nstall/|[g]lim_rosnode"; sleep 1
[ $ok = 1 ] && python3 "$HERE/r17_drive_map.py" "$OUT/rec" "$OUT/map" --body-mask "$OUT/robot.urdf" 2>&1 | tail -3 | tee -a "$OUT/run.txt"
