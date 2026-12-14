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
  PROGRAMS scripts/synthetic_ground_detector.py scripts/sim_imu_adapter.py scripts/sim_sensor_fault_gate.py
  DESTINATION lib/${PROJECT_NAME}
)

# Simulation-only surroundings (visual micro-relief + trees/bushes/rocks):
# generated deterministically from config/terrain.yaml at build time instead
# of committing meshes.
set(TERRAIN_MODELS_DIR ${CMAKE_CURRENT_BINARY_DIR}/models)
set(TERRAIN_OUTPUTS
  ${TERRAIN_MODELS_DIR}/ika_terrain_relief/meshes/terrain_relief.obj
  ${TERRAIN_MODELS_DIR}/ika_terrain_features/model.sdf)
add_custom_command(
  OUTPUT ${TERRAIN_OUTPUTS}
  COMMAND python3 ${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate_terrain.py
          ${CMAKE_CURRENT_SOURCE_DIR}/config/terrain.yaml ${TERRAIN_MODELS_DIR}
  DEPENDS scripts/generate_terrain.py config/terrain.yaml
  COMMENT "Generating simulation-only terrain models"
)
add_custom_target(terrain_models ALL DEPENDS ${TERRAIN_OUTPUTS})
install(DIRECTORY ${TERRAIN_MODELS_DIR}/ DESTINATION share/${PROJECT_NAME}/models)

# MVP R16 rough-terrain test world + ground-truth manifest, generated from
# config/rough_terrain.yaml at build time (simulation only).
set(ROUGH_DIR ${CMAKE_CURRENT_BINARY_DIR}/rough_terrain)
set(ROUGH_OUTPUTS ${ROUGH_DIR}/rough_terrain.sdf ${ROUGH_DIR}/rough_terrain_manifest.yaml
  ${ROUGH_DIR}/models/ika_rough_mountain/meshes/mountain.obj)
add_custom_command(
  OUTPUT ${ROUGH_OUTPUTS}
  COMMAND python3 ${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate_rough_terrain.py
          ${CMAKE_CURRENT_SOURCE_DIR}/config/rough_terrain.yaml ${ROUGH_DIR}
  DEPENDS scripts/generate_rough_terrain.py scripts/sim_textures.py config/rough_terrain.yaml
  COMMENT "Generating the simulation-only rough-terrain world"
)
add_custom_target(rough_terrain_world ALL DEPENDS ${ROUGH_OUTPUTS})
install(FILES ${ROUGH_DIR}/rough_terrain.sdf DESTINATION share/${PROJECT_NAME}/worlds)
install(FILES ${ROUGH_DIR}/rough_terrain_manifest.yaml DESTINATION share/${PROJECT_NAME}/config)
install(DIRECTORY ${ROUGH_DIR}/models/ DESTINATION share/${PROJECT_NAME}/models)

# R17 colour demo (2026-12-07): the same world with matte textures, models prefixed tex_ (simulation only).
set(ROUGH_TEX_DIR ${CMAKE_CURRENT_BINARY_DIR}/rough_terrain_textured)
set(ROUGH_TEX_OUTPUTS ${ROUGH_TEX_DIR}/rough_terrain_textured.sdf
  ${ROUGH_TEX_DIR}/models/tex_ika_rough_mountain/meshes/mountain.obj)
add_custom_command(
  OUTPUT ${ROUGH_TEX_OUTPUTS}
  COMMAND python3 ${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate_rough_terrain.py
          ${CMAKE_CURRENT_SOURCE_DIR}/config/rough_terrain.yaml ${ROUGH_TEX_DIR} --textured
  DEPENDS scripts/generate_rough_terrain.py scripts/sim_textures.py config/rough_terrain.yaml
  COMMENT "Generating the textured rough-terrain world (R17 colour demo)"
)
add_custom_target(rough_terrain_textured_world ALL DEPENDS ${ROUGH_TEX_OUTPUTS})
install(FILES ${ROUGH_TEX_DIR}/rough_terrain_textured.sdf DESTINATION share/${PROJECT_NAME}/worlds)
install(DIRECTORY ${ROUGH_TEX_DIR}/models/ DESTINATION share/${PROJECT_NAME}/models)

# Natural terrain (2026-12-12): hills, a steep mountain, a rocky field and gullies as heightfield meshes with
# half-buried stones and trees, generated from config/natural_terrain.yaml (simulation only).
set(NATURAL_DIR ${CMAKE_CURRENT_BINARY_DIR}/natural_terrain)
set(NATURAL_OUTPUTS ${NATURAL_DIR}/natural_terrain.sdf ${NATURAL_DIR}/natural_terrain_manifest.yaml
  ${NATURAL_DIR}/natural_terrain_hills.npz ${NATURAL_DIR}/natural_terrain_mountain.npz
  ${NATURAL_DIR}/natural_terrain_rocky.npz ${NATURAL_DIR}/natural_terrain_gullies.npz)
add_custom_command(
  OUTPUT ${NATURAL_OUTPUTS}
  COMMAND python3 ${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate_natural_terrain.py
          ${CMAKE_CURRENT_SOURCE_DIR}/config/natural_terrain.yaml ${NATURAL_DIR}
  DEPENDS scripts/generate_natural_terrain.py scripts/generate_rough_terrain.py scripts/sim_textures.py
          config/natural_terrain.yaml
  COMMENT "Generating the simulation-only natural-terrain world"
)
add_custom_target(natural_terrain_world ALL DEPENDS ${NATURAL_OUTPUTS})
install(FILES ${NATURAL_DIR}/natural_terrain.sdf DESTINATION share/${PROJECT_NAME}/worlds)
install(FILES ${NATURAL_DIR}/natural_terrain_manifest.yaml ${NATURAL_DIR}/natural_terrain_hills.npz
  ${NATURAL_DIR}/natural_terrain_mountain.npz ${NATURAL_DIR}/natural_terrain_rocky.npz
  ${NATURAL_DIR}/natural_terrain_gullies.npz DESTINATION share/${PROJECT_NAME}/config)
install(DIRECTORY ${NATURAL_DIR}/models/ DESTINATION share/${PROJECT_NAME}/models)

# The same natural terrain with matte textures for the colour tests, models prefixed texn_ (simulation only).
set(NATURAL_TEX_DIR ${CMAKE_CURRENT_BINARY_DIR}/natural_terrain_textured)
set(NATURAL_TEX_OUTPUTS ${NATURAL_TEX_DIR}/natural_terrain_textured.sdf)
add_custom_command(
  OUTPUT ${NATURAL_TEX_OUTPUTS}
  COMMAND python3 ${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate_natural_terrain.py
          ${CMAKE_CURRENT_SOURCE_DIR}/config/natural_terrain.yaml ${NATURAL_TEX_DIR} --textured
  DEPENDS scripts/generate_natural_terrain.py scripts/generate_rough_terrain.py scripts/sim_textures.py
          config/natural_terrain.yaml
  COMMENT "Generating the textured natural-terrain world (colour tests)"
)
add_custom_target(natural_terrain_textured_world ALL DEPENDS ${NATURAL_TEX_OUTPUTS})
install(FILES ${NATURAL_TEX_DIR}/natural_terrain_textured.sdf DESTINATION share/${PROJECT_NAME}/worlds)
install(DIRECTORY ${NATURAL_TEX_DIR}/models/ DESTINATION share/${PROJECT_NAME}/models)

# Second natural world (2026-12-13): forest, scree flank and saddle from config/natural_terrain_2.yaml, its own world
# file so the first world's load and tests stay as they are (simulation only).
set(NATURAL2_DIR ${CMAKE_CURRENT_BINARY_DIR}/natural_terrain_2)
set(NATURAL2_OUTPUTS ${NATURAL2_DIR}/natural_terrain_2.sdf ${NATURAL2_DIR}/natural_terrain_2_manifest.yaml
  ${NATURAL2_DIR}/natural_terrain_forest.npz ${NATURAL2_DIR}/natural_terrain_scree.npz
  ${NATURAL2_DIR}/natural_terrain_saddle.npz)
add_custom_command(
  OUTPUT ${NATURAL2_OUTPUTS}
  COMMAND python3 ${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate_natural_terrain.py
          ${CMAKE_CURRENT_SOURCE_DIR}/config/natural_terrain_2.yaml ${NATURAL2_DIR}
  DEPENDS scripts/generate_natural_terrain.py scripts/generate_rough_terrain.py scripts/sim_textures.py
          config/natural_terrain_2.yaml
  COMMENT "Generating the second simulation-only natural-terrain world"
)
add_custom_target(natural_terrain_2_world ALL DEPENDS ${NATURAL2_OUTPUTS})
install(FILES ${NATURAL2_DIR}/natural_terrain_2.sdf DESTINATION share/${PROJECT_NAME}/worlds)
install(FILES ${NATURAL2_DIR}/natural_terrain_2_manifest.yaml ${NATURAL2_DIR}/natural_terrain_forest.npz
  ${NATURAL2_DIR}/natural_terrain_scree.npz ${NATURAL2_DIR}/natural_terrain_saddle.npz
  DESTINATION share/${PROJECT_NAME}/config)
install(DIRECTORY ${NATURAL2_DIR}/models/ DESTINATION share/${PROJECT_NAME}/models)

set(NATURAL2_TEX_DIR ${CMAKE_CURRENT_BINARY_DIR}/natural_terrain_2_textured)
set(NATURAL2_TEX_OUTPUTS ${NATURAL2_TEX_DIR}/natural_terrain_2_textured.sdf)
add_custom_command(
  OUTPUT ${NATURAL2_TEX_OUTPUTS}
  COMMAND python3 ${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate_natural_terrain.py
          ${CMAKE_CURRENT_SOURCE_DIR}/config/natural_terrain_2.yaml ${NATURAL2_TEX_DIR} --textured
  DEPENDS scripts/generate_natural_terrain.py scripts/generate_rough_terrain.py scripts/sim_textures.py
          config/natural_terrain_2.yaml
  COMMENT "Generating the textured second natural-terrain world (colour tests)"
)
add_custom_target(natural_terrain_2_textured_world ALL DEPENDS ${NATURAL2_TEX_OUTPUTS})
install(FILES ${NATURAL2_TEX_DIR}/natural_terrain_2_textured.sdf DESTINATION share/${PROJECT_NAME}/worlds)
install(DIRECTORY ${NATURAL2_TEX_DIR}/models/ DESTINATION share/${PROJECT_NAME}/models)

# Third natural world (2026-12-13): narrow ridge, crater basin and rock benches from config/natural_terrain_3.yaml,
# its own world file so the other worlds' loads and tests stay as they are (simulation only).
set(NATURAL3_DIR ${CMAKE_CURRENT_BINARY_DIR}/natural_terrain_3)
set(NATURAL3_OUTPUTS ${NATURAL3_DIR}/natural_terrain_3.sdf ${NATURAL3_DIR}/natural_terrain_3_manifest.yaml
  ${NATURAL3_DIR}/natural_terrain_ridge.npz ${NATURAL3_DIR}/natural_terrain_basin.npz
  ${NATURAL3_DIR}/natural_terrain_benches.npz)
add_custom_command(
  OUTPUT ${NATURAL3_OUTPUTS}
  COMMAND python3 ${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate_natural_terrain.py
          ${CMAKE_CURRENT_SOURCE_DIR}/config/natural_terrain_3.yaml ${NATURAL3_DIR}
  DEPENDS scripts/generate_natural_terrain.py scripts/generate_rough_terrain.py scripts/sim_textures.py
          config/natural_terrain_3.yaml
  COMMENT "Generating the third simulation-only natural-terrain world"
)
add_custom_target(natural_terrain_3_world ALL DEPENDS ${NATURAL3_OUTPUTS})
install(FILES ${NATURAL3_DIR}/natural_terrain_3.sdf DESTINATION share/${PROJECT_NAME}/worlds)
install(FILES ${NATURAL3_DIR}/natural_terrain_3_manifest.yaml ${NATURAL3_DIR}/natural_terrain_ridge.npz
  ${NATURAL3_DIR}/natural_terrain_basin.npz ${NATURAL3_DIR}/natural_terrain_benches.npz
  DESTINATION share/${PROJECT_NAME}/config)
install(DIRECTORY ${NATURAL3_DIR}/models/ DESTINATION share/${PROJECT_NAME}/models)

set(NATURAL3_TEX_DIR ${CMAKE_CURRENT_BINARY_DIR}/natural_terrain_3_textured)
set(NATURAL3_TEX_OUTPUTS ${NATURAL3_TEX_DIR}/natural_terrain_3_textured.sdf)
add_custom_command(
  OUTPUT ${NATURAL3_TEX_OUTPUTS}
  COMMAND python3 ${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate_natural_terrain.py
          ${CMAKE_CURRENT_SOURCE_DIR}/config/natural_terrain_3.yaml ${NATURAL3_TEX_DIR} --textured
  DEPENDS scripts/generate_natural_terrain.py scripts/generate_rough_terrain.py scripts/sim_textures.py
          config/natural_terrain_3.yaml
  COMMENT "Generating the textured third natural-terrain world (colour tests)"
)
add_custom_target(natural_terrain_3_textured_world ALL DEPENDS ${NATURAL3_TEX_OUTPUTS})
install(FILES ${NATURAL3_TEX_DIR}/natural_terrain_3_textured.sdf DESTINATION share/${PROJECT_NAME}/worlds)
install(DIRECTORY ${NATURAL3_TEX_DIR}/models/ DESTINATION share/${PROJECT_NAME}/models)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_synthetic_detector test/test_synthetic_detector.py TIMEOUT 60)
  ament_add_pytest_test(test_sim_imu_adapter test/test_sim_imu_adapter.py TIMEOUT 60)
  ament_add_pytest_test(test_sim_sensor_fault_gate test/test_sim_sensor_fault_gate.py TIMEOUT 60)
  ament_add_pytest_test(test_terrain test/test_terrain.py TIMEOUT 120)
  ament_add_pytest_test(test_rough_terrain test/test_rough_terrain.py TIMEOUT 120)
  ament_add_pytest_test(test_natural_terrain test/test_natural_terrain.py TIMEOUT 180)
endif()

ament_package()
