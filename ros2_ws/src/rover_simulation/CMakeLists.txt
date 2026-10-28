cmake_minimum_required(VERSION 3.8)
project(rover_simulation)
find_package(ament_cmake REQUIRED)

install(
  DIRECTORY worlds launch config
  DESTINATION share/${PROJECT_NAME}
)

# Bridge QoS is derived from the frozen contract registries, not copied.
install(
  FILES
    ${CMAKE_CURRENT_SOURCE_DIR}/../../../compatibility/topic_contract.yaml
    ${CMAKE_CURRENT_SOURCE_DIR}/../../../compatibility/qos_profiles.yaml
  DESTINATION share/${PROJECT_NAME}/contract
)

install(
  PROGRAMS scripts/synthetic_ground_detector.py scripts/sim_imu_adapter.py
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_synthetic_detector test/test_synthetic_detector.py TIMEOUT 60)
  ament_add_pytest_test(test_sim_imu_adapter test/test_sim_imu_adapter.py TIMEOUT 60)
endif()

ament_package()
