#!/usr/bin/env bash
# Spawn the test-only toy-dog model 3.5 m in front of the rover in a running simulation (sim container),
# to see the known weakness: the 4-class detector reports it as `person` (AI-PROBE-001, 228/228 frames).
#   docker exec ika-demo-sim bash -lc 'source /opt/ros/humble/setup.bash && bash /workspace/IKA/ai/tools/spawn_test_dog.sh'
# Fuel GoogleResearch/Dog (CC-BY 4.0), a scanned 23 cm plush toy, scaled x3 (about 0.7 m). Not in the world file.
set -euo pipefail
: "${GZ_PARTITION:?GZ_PARTITION missing: load your .env profile}"
export IGN_PARTITION="$GZ_PARTITION"
U=https://fuel.gazebosim.org/1.0/GoogleResearch/models/Dog/1/files/meshes/model.obj
DOG="<sdf version=\\\"1.8\\\"><model name=\\\"test_dog\\\"><static>true</static><link name=\\\"l\\\"><visual name=\\\"v\\\"><geometry><mesh><uri>$U</uri><scale>3 3 3</scale></mesh></geometry></visual><collision name=\\\"c\\\"><geometry><mesh><uri>$U</uri><scale>3 3 3</scale></mesh></geometry></collision></link></model></sdf>"
ign service -s /world/ika_survey_field/create --reqtype ignition.msgs.EntityFactory --reptype ignition.msgs.Boolean \
  --timeout 60000 --req "sdf: \"$DOG\", name: \"test_dog\", pose: {position: {x: 3.5, y: 0.0, z: 0}, orientation: {z: 0.707, w: 0.707}}" \
  | grep -q "data: true" && echo "spawned test_dog" || echo "FAILED to spawn test_dog"
