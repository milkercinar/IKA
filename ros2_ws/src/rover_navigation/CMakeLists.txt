cmake_minimum_required(VERSION 3.8)
project(rover_navigation)
find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch config
  DESTINATION share/${PROJECT_NAME}
)

install(
  PROGRAMS
    scripts/check_velocity_authority.py
    scripts/demonstrate_humble_stale_scan_fail_open.sh
    scripts/lio_map_bridge.py
    scripts/map_projection.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
