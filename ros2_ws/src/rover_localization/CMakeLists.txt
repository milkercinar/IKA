cmake_minimum_required(VERSION 3.8)
project(rover_localization)
find_package(ament_cmake REQUIRED)

install(
  DIRECTORY config launch
  DESTINATION share/${PROJECT_NAME}
)

install(
  PROGRAMS scripts/base_footprint_publisher.py
  DESTINATION lib/${PROJECT_NAME}
)

# Frame/topic ownership is checked against the frozen contract registries.
install(
  FILES
    ${CMAKE_CURRENT_SOURCE_DIR}/../../../compatibility/topic_contract.yaml
    ${CMAKE_CURRENT_SOURCE_DIR}/../../../compatibility/frames.yaml
  DESTINATION share/${PROJECT_NAME}/contract
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_local_ekf_config test/test_local_ekf_config.py TIMEOUT 60)
  ament_add_pytest_test(test_base_footprint test/test_base_footprint.py TIMEOUT 60)
endif()

ament_package()
