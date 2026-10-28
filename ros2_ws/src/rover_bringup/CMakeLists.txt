cmake_minimum_required(VERSION 3.8)
project(rover_bringup)
find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(launch_testing_ament_cmake REQUIRED)
  # Headless Gazebo smoke test (MVP R2); needs the Jammy/Humble/Fortress sim image.
  add_launch_test(test/test_sim_smoke.py TIMEOUT 180)
endif()

ament_package()
