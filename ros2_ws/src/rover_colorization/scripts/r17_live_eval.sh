#!/usr/bin/env bash
# R17 live colorization measurement (simulation only): the full simulation with a camera rig, the live colorizer
# (r17_live_colorize.py), the probe (r17_live_probe.py) and the test-only drive pattern, then everything stops.
# Usage: r17_live_eval.sh OUT_DIR LAYOUT [PROBE_SECONDS=90]   (one Gazebo at a time; needs this worktree built)
# R17_RIG_ARGS: r17_rig_renders.py options; R17_LAUNCH_ARGS: sim.launch.py arguments; R17_COLOR_ARGS: colorizer options
set -u
OUT="$1"; LAYOUT="$2"; DUR="${3:-90}"
HERE="$(cd "$(dirname "$0")" && pwd)"
WT="$(cd "$HERE/../../../.." && pwd)"
mkdir -p "$OUT"
cd "$WT" || exit 1
set +u; source scripts/native_env.sh oguzhan > /dev/null 2>&1; set -u
python3 "$HERE/r17_rig_renders.py" "$LAYOUT" "$OUT/rig.yaml" ${R17_RIG_ARGS:-} || exit 1
xacro "$(ros2 pkg prefix rover_description)/share/rover_description/urdf/ika_rover.urdf.xacro" > "$OUT/robot.urdf" || exit 1
FIRST=$(python3 -c "import yaml,sys; print(yaml.safe_load(open(sys.argv[1]))['cameras'][0]['name'])" "$OUT/rig.yaml")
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
  python3 "$HERE/r17_live_colorize.py" "$OUT/rig.yaml" "$OUT/robot.urdf" ${R17_COLOR_ARGS:-} > "$OUT/colorize.log" 2>&1 &
  CP=$!
  sleep "${R17_SETTLE:-15}"
  python3 "$HERE/r17_live_probe.py" "$OUT/probe" --duration "$DUR" > "$OUT/probe.log" 2>&1 &
  PP=$!
  sleep 5
  python3 "$HERE/r17_drive_cmd.py" > "$OUT/cmd.log" 2>&1
  wait $PP
  tail -1 "$OUT/probe.log" | tee -a "$OUT/run.txt"
  kill -INT $CP 2>/dev/null
fi
kill -INT $LP 2>/dev/null; sleep 8
pkill -INT -u "$USER" -f "[r]os2 launch rover_bringup sim.launch.py|[i]gn gazebo|[r]17_live_colorize" ; sleep 4
pkill -KILL -u "$USER" -f "[i]gn gazebo|/opt/ros/humble/lib/|${WT}/ros2_ws/[i]nstall/|[g]lim_rosnode|[r]17_live_colorize|[r]17_live_probe"; sleep 1
