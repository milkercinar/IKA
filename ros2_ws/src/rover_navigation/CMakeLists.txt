cmake_minimum_required(VERSION 3.8)
project(rover_navigation)
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_components REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(nav2_behaviors REQUIRED)
find_package(nav2_core REQUIRED)
find_package(nav2_costmap_2d REQUIRED)
find_package(nav2_msgs REQUIRED)
find_package(nav2_util REQUIRED)
find_package(pluginlib REQUIRED)
find_package(tf2 REQUIRED)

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

# EXP_TERRAIN_NAT_005 candidate: Nav2 PoseProgressChecker on the map-frame (GLIM) pose; tracks slipping in place
# look like progress in odom.
find_package(nav2_core REQUIRED)
find_package(nav2_controller REQUIRED)
find_package(nav2_util REQUIRED)
find_package(pluginlib REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(tf2_ros REQUIRED)
find_package(tf2_geometry_msgs REQUIRED)
add_library(map_frame_progress_checker SHARED src/map_frame_progress_checker.cpp)
target_compile_features(map_frame_progress_checker PUBLIC cxx_std_17)
ament_target_dependencies(map_frame_progress_checker rclcpp nav2_core nav2_controller nav2_util pluginlib
  geometry_msgs tf2_ros tf2_geometry_msgs)
pluginlib_export_plugin_description_file(nav2_core progress_checker_plugins.xml)


# EscapeBackUp behavior_server plugin (ADR 2026-12-10 "Sıkışmadan kaçış: EscapeBackUp").
add_library(escape_back_up_behavior SHARED src/escape_back_up.cpp)
target_compile_features(escape_back_up_behavior PUBLIC cxx_std_17)
target_include_directories(escape_back_up_behavior PRIVATE include)
ament_target_dependencies(escape_back_up_behavior
  rclcpp geometry_msgs nav2_behaviors nav2_core nav2_costmap_2d nav2_msgs nav2_util pluginlib tf2)
pluginlib_export_plugin_description_file(nav2_core behavior_plugins.xml)


install(
  TARGETS lidar_self_filter_component map_frame_progress_checker escape_back_up_behavior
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
  ament_add_pytest_test(test_planner_fallback test/test_planner_fallback.py TIMEOUT 60)
  find_package(ament_cmake_gtest REQUIRED)
  # EXP_TERRAIN_005 near-field ground filter (header-only logic used by lidar_self_filter).
  ament_add_gtest(test_ray_ground_filter test/test_ray_ground_filter.cpp)
  target_include_directories(test_ray_ground_filter PRIVATE include)
  # EXP_TERRAIN_NAT_005: the map-frame progress checker through pluginlib (needs the installed plugin index).
  find_package(rclcpp_lifecycle REQUIRED)
  ament_add_gtest(test_map_frame_progress_checker test/test_map_frame_progress_checker.cpp TIMEOUT 60)
  ament_target_dependencies(test_map_frame_progress_checker rclcpp rclcpp_lifecycle nav2_core pluginlib
    geometry_msgs tf2_ros)
  ament_add_gtest(test_escape_check test/test_escape_check.cpp)
  target_include_directories(test_escape_check PRIVATE include)
  ament_target_dependencies(test_escape_check geometry_msgs nav2_costmap_2d)
endif()

ament_package()
