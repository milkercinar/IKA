cmake_minimum_required(VERSION 3.8)
project(rover_description)
find_package(ament_cmake REQUIRED)

install(
  DIRECTORY urdf launch rviz config
  DESTINATION share/${PROJECT_NAME}
)

# Single source of truth for the simulation-only geometry lives at the
# repository root; install it next to the description instead of copying it.
install(
  FILES
    ${CMAKE_CURRENT_SOURCE_DIR}/../../../config/simulation/sandbox_dimensions.yaml
    ${CMAKE_CURRENT_SOURCE_DIR}/../../../config/simulation/sensor_models.yaml
    ${CMAKE_CURRENT_SOURCE_DIR}/../../../config/simulation/vehicle_model.yaml
  DESTINATION share/${PROJECT_NAME}/config
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_description test/test_description.py TIMEOUT 120)
endif()

ament_package()
