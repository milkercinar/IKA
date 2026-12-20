cmake_minimum_required(VERSION 3.8)
project(rover_bringup)
find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch rviz
  DESTINATION share/${PROJECT_NAME}
)

# Manual-check tool (simulation evaluation only, reads test-only ground truth).
install(
  PROGRAMS scripts/localization_error_monitor.py scripts/record_demo_bag.sh
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(launch_testing_ament_cmake REQUIRED)
  # Headless Gazebo smoke test (MVP R2); needs the Jammy/Humble/Fortress sim image.
  add_launch_test(test/test_sim_smoke.py TIMEOUT 180)
  # Headless sensor contract test (MVP R3).
  add_launch_test(test/test_sim_sensors.py TIMEOUT 240)
  # Headless tracked-drive/watchdog test (MVP R4).
  add_launch_test(test/test_sim_drive.py TIMEOUT 300)
  # Headless local-EKF / TF ownership test (MVP R5, EXP_SLAM_002).
  add_launch_test(test/test_sim_localization.py TIMEOUT 300)
  # Headless GLIM LiDAR-inertial mapping / map -> odom test (MVP R6, EXP_SLAM_001 LIO slice).
  add_launch_test(test/test_sim_mapping.py TIMEOUT 420)
  # rover_vehicle LiDAR/command freshness interlock vs Humble Collision Monitor fail-open (MVP R7); no Gazebo.
  add_launch_test(test/test_freshness_interlock.py TIMEOUT 120)
  # Headless Nav2 + teleop command-chain acceptance (MVP R8, EXP_NAV_001).
  add_launch_test(test/test_sim_navigation.py TIMEOUT 900)
  # Headless SurveyArea coverage + evidence state (MVP R13 slice 1, EXP_SURVEY_001).
  add_launch_test(test/test_sim_survey.py TIMEOUT 7800)
  add_launch_test(test/test_sim_survey_faults.py TIMEOUT 3600)
  # R12 localization loss during a survey (EXP_SURVEY_005; lio_map_bridge test hook).
  add_launch_test(test/test_sim_survey_localization.py TIMEOUT 3600)
  # R12 LiDAR loss (EXP_SURVEY_006; sim.launch.py lidar_fault_gate:=true) and detector silence
  # (EXP_SURVEY_007; synthetic detector force_silent) during a survey.
  add_launch_test(test/test_sim_survey_lidar.py TIMEOUT 3600)
  add_launch_test(test/test_sim_lidar_outage_long.py TIMEOUT 2400)
  add_launch_test(test/test_sim_survey_detector_silence.py TIMEOUT 3600)
  # R12 low battery (EXP_SURVEY_008): warning refuses a new survey, critical retraces the own path.
  add_launch_test(test/test_sim_survey_battery.py TIMEOUT 3600)
  add_launch_test(test/test_sim_terrain_negative.py TIMEOUT 4800)
  # EXP_NAV_035 findings (2026-12-09): the battery's approach angles to the pit centre and the trench end.
  add_launch_test(test/test_sim_terrain_hazard_approach.py TIMEOUT 4800)
  add_launch_test(test/test_sim_terrain_slopes.py TIMEOUT 4800)
  add_launch_test(test/test_sim_terrain_mountain.py TIMEOUT 4800)
  # Natural terrain (2026-12-12): rugged heightfields with stones and trees; IKA_NAT_TERRAIN picks the terrain.
  add_launch_test(test/test_sim_terrain_natural.py TIMEOUT 7200)
  # R18.2 Z6 featureless plain (EXP_ROBUST_002); not in the release suites yet.
  add_launch_test(test/test_sim_terrain_plain.py TIMEOUT 2400)
  # R18.3 Z1 micro relief + Z2 gravel lane (EXP_ROBUST_003).
  add_launch_test(test/test_sim_terrain_rough.py TIMEOUT 2400)
  # R18.4 Z3 grass lane (exploratory, EXP_ROBUST_004) and R18.5 Z4 low-friction lane (EXP_ROBUST_005).
  add_launch_test(test/test_sim_terrain_grass.py TIMEOUT 2400)
  add_launch_test(test/test_sim_terrain_tall_grass.py TIMEOUT 2400)
  add_launch_test(test/test_sim_terrain_low_grass.py TIMEOUT 2400)
  add_launch_test(test/test_sim_terrain_ditch.py TIMEOUT 2400)
  add_launch_test(test/test_sim_terrain_slippery.py TIMEOUT 2400)
  # R14 suspected-hazard keep-out and replanning (EXP_HAZARD_001).
  add_launch_test(test/test_sim_hazard.py TIMEOUT 3600)
  # Headless end-to-end survey over MQTT through rover_gateway (MVP R9, EXP_GATEWAY_001);
  # needs a broker at MQTT_HOST:MQTT_PORT (see the test docstring).
  add_launch_test(test/test_sim_gateway_survey.py TIMEOUT 3600)
  # Broker outage during a survey (MVP R12, EXP_GATEWAY_002); needs a broker and the outage
  # harness that stops/starts it on request (see the test docstring).
  add_launch_test(test/test_sim_gateway_reconnect.py TIMEOUT 3600)
  # Operator stop over MQTT during a survey (MVP R12, EXP_GATEWAY_003); needs a broker.
  add_launch_test(test/test_sim_gateway_stop.py TIMEOUT 2400)
  # R11 detections -> MQTT (EXP_GATEWAY_004; stand-in detector unless R11_REAL_DETECTOR=1).
  add_launch_test(test/test_sim_gateway_detections.py TIMEOUT 900)
  # Core colorized 3D output in the canonical bringup (MVP R15, EXP_COLOR_001).
  add_launch_test(test/test_sim_colorized_points.py TIMEOUT 900)
  # R11: detections:=true starts the detector only with onnxruntime + model file, never blocks the sim.
  add_launch_test(test/test_sim_detections.py TIMEOUT 300)
endif()

ament_package()
