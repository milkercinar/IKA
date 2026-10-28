cmake_minimum_required(VERSION 3.8)
project(rover_vehicle)
find_package(ament_cmake REQUIRED)

install(
  PROGRAMS scripts/rover_vehicle_node.py
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_rover_vehicle test/test_rover_vehicle.py TIMEOUT 60)
endif()

ament_package()
