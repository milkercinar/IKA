cmake_minimum_required(VERSION 3.8)
project(rover_navigation)
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_components REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(nav2_core REQUIRED)
find_package(nav2_costmap_2d REQUIRED)
find_package(nav2_util REQUIRED)
find_package(pluginlib REQUIRED)
find_package(rclcpp_lifecycle REQUIRED)
find_package(tf2_ros REQUIRED)

# Own-body LiDAR filter composed with pointcloud_to_laserscan (ADR 2026-11-07 R7).
add_library(lidar_self_filter_component SHARED src/lidar_self_filter.cpp)
target_compile_features(lidar_self_filter_component PUBLIC cxx_std_17)
target_include_directories(lidar_self_filter_component PRIVATE include)
ament_target_dependencies(lidar_self_filter_component rclcpp rclcpp_components sensor_msgs)
rclcpp_components_register_node(
  lidar_self_filter_component
  PLUGIN "rover_navigation::LidarSelfFilter"
  EXECUTABLE lidar_self_filter
)
# lidar_scan_container's container: component_container with the executor destroyed before the component
# libraries are unloaded (shutdown segfault, EXP_SHUTDOWN_001).
add_executable(scan_container src/scan_container.cpp)
target_compile_features(scan_container PUBLIC cxx_std_17)
target_link_libraries(scan_container rclcpp_components::component_manager)
ament_target_dependencies(scan_container rclcpp rclcpp_components)
install(TARGETS scan_container DESTINATION lib/${PROJECT_NAME})

# EXP_NAV_017: retreat along the own driven track (Nav2 planner plugin, operator-goal recovery only).
add_library(driven_track_retreat_planner SHARED src/driven_track_retreat_planner.cpp)
target_compile_features(driven_track_retreat_planner PUBLIC cxx_std_17)
target_include_directories(driven_track_retreat_planner PRIVATE include)
ament_target_dependencies(driven_track_retreat_planner
  rclcpp rclcpp_lifecycle geometry_msgs nav_msgs nav2_core nav2_costmap_2d nav2_util pluginlib tf2_ros)
pluginlib_export_plugin_description_file(nav2_core driven_track_retreat_plugin.xml)

install(
  TARGETS lidar_self_filter_component driven_track_retreat_planner
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin
)

install(
  DIRECTORY launch config behavior_trees
  DESTINATION share/${PROJECT_NAME}
)

install(
  PROGRAMS
    scripts/check_velocity_authority.py
    scripts/demonstrate_humble_stale_scan_fail_open.sh
    scripts/glim_ground_thinning.py
    scripts/lio_map_bridge.py
    scripts/map_projection.py
    scripts/navigation_status_relay.py
  DESTINATION lib/${PROJECT_NAME}
)
# Pure helper module imported by map_projection.py (R16); installed next to it.
install(FILES scripts/terrain_hazards.py DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_terrain_hazards test/test_terrain_hazards.py TIMEOUT 120)
  ament_add_pytest_test(test_lio_map_bridge test/test_lio_map_bridge.py TIMEOUT 120)
  find_package(ament_cmake_gtest REQUIRED)
  # EXP_TERRAIN_005 near-field ground filter (header-only logic used by lidar_self_filter).
  ament_add_gtest(test_ray_ground_filter test/test_ray_ground_filter.cpp)
  target_include_directories(test_ray_ground_filter PRIVATE include)
  ament_add_gtest(test_driven_track test/test_driven_track.cpp)
  target_include_directories(test_driven_track PRIVATE include)
endif()

ament_package()
