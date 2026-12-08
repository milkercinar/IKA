cmake_minimum_required(VERSION 3.8)
project(rover_ground_anomaly)
find_package(ament_cmake REQUIRED)

# Python module installed next to the node script (avoids setuptools/packaging conflicts).
install(DIRECTORY ${PROJECT_NAME} DESTINATION lib/${PROJECT_NAME} PATTERN "__pycache__" EXCLUDE)
install(DIRECTORY config launch DESTINATION share/${PROJECT_NAME})

# Topic names, frames, and QoS profiles are installed from their single source of truth.
install(
  FILES
    ${CMAKE_CURRENT_SOURCE_DIR}/../../../compatibility/topic_contract.yaml
    ${CMAKE_CURRENT_SOURCE_DIR}/../../../compatibility/qos_profiles.yaml
  DESTINATION share/${PROJECT_NAME}/contract
)

install(PROGRAMS scripts/ground_anomaly_node.py DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_ground_clustering test/test_ground_clustering.py TIMEOUT 60)
  ament_add_pytest_test(test_ground_anomaly_node test/test_ground_anomaly_node.py TIMEOUT 120)
endif()

ament_package()
