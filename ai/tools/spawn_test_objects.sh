#!/usr/bin/env bash
# Spawn test-only objects in front of the rover in a running canonical Gazebo world (sim container).
# They exist only in that running simulation; the world file is not changed. Used to see the
# detection node (person, backpack) and the colorization node (red reference box) at work.
#   bash ai/tools/spawn_test_objects.sh
# Fuel models are cached under $IGN_FUEL_CACHE_PATH (e.g. /data/ika/fuel_cache); first use downloads them.
set -euo pipefail
: "${GZ_PARTITION:?GZ_PARTITION missing: load your .env profile}"
export IGN_PARTITION="$GZ_PARTITION"
WORLD=ika_survey_field

create() {  # name, request body
  ign service -s "/world/$WORLD/create" --reqtype ignition.msgs.EntityFactory \
    --reptype ignition.msgs.Boolean --timeout 60000 --req "$2" | grep -q "data: true" \
    && echo "spawned $1" || echo "FAILED to spawn $1"
}

# person facing the rover, 5 m ahead (Gazebo Fuel, CC0)
create test_person 'sdf_filename: "https://fuel.gazebosim.org/1.0/OpenRobotics/models/Casual female/4", name: "test_person", pose: {position: {x: 5.0, y: 0.6, z: 0}, orientation: {z: 1.0, w: 0.0}}'
# backpack, 3.5 m ahead (Gazebo Fuel, CC0) - the inert marker class
create test_backpack 'sdf_filename: "https://fuel.gazebosim.org/1.0/OpenRobotics/models/JanSport Backpack Red/6", name: "test_backpack", pose: {position: {x: 3.5, y: -0.8, z: 0}, orientation: {z: 0.84, w: 0.54}}'
# 1 m red reference box with collision, 4 m ahead and 2.5 m to the left (colorization check)
BOX='<sdf version=\"1.8\"><model name=\"test_red_box\"><static>true</static><link name=\"l\"><collision name=\"c\"><geometry><box><size>1 1 1</size></box></geometry></collision><visual name=\"v\"><geometry><box><size>1 1 1</size></box></geometry><material><ambient>1 0 0 1</ambient><diffuse>1 0 0 1</diffuse></material></visual></link></model></sdf>'
create test_red_box "sdf: \"$BOX\", pose: {position: {x: 4.0, y: 2.5, z: 0.5}}"
