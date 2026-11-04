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

# Visual-only terrain micro-relief: generated deterministically from
# config/terrain_relief.yaml at build time instead of committing a mesh.
set(TERRAIN_MODELS_DIR ${CMAKE_CURRENT_BINARY_DIR}/models)
set(TERRAIN_MESH ${TERRAIN_MODELS_DIR}/ika_terrain_relief/meshes/terrain_relief.obj)
add_custom_command(
  OUTPUT ${TERRAIN_MESH}
  COMMAND python3 ${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate_terrain_relief.py
          ${CMAKE_CURRENT_SOURCE_DIR}/config/terrain_relief.yaml ${TERRAIN_MODELS_DIR}
  DEPENDS scripts/generate_terrain_relief.py config/terrain_relief.yaml
  COMMENT "Generating simulation-only terrain micro-relief"
)
add_custom_target(terrain_relief ALL DEPENDS ${TERRAIN_MESH})
install(DIRECTORY ${TERRAIN_MODELS_DIR}/ DESTINATION share/${PROJECT_NAME}/models)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_synthetic_detector test/test_synthetic_detector.py TIMEOUT 60)
  ament_add_pytest_test(test_sim_imu_adapter test/test_sim_imu_adapter.py TIMEOUT 60)
  ament_add_pytest_test(test_terrain_relief test/test_terrain_relief.py TIMEOUT 120)
endif()

ament_package()
