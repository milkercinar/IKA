cmake_minimum_required(VERSION 3.8)
project(rover_perception)
find_package(ament_cmake REQUIRED)

# The Python module is installed next to the node script (scripts put their own directory on sys.path).
# ament_python_install_package() is avoided: it needs setuptools, and the laptop AI image currently has
# pip setuptools 84 (pulled by torch) with Jammy packaging 21.3, which fails with a canonicalize_version error.
install(DIRECTORY ${PROJECT_NAME} DESTINATION lib/${PROJECT_NAME} PATTERN "__pycache__" EXCLUDE)

install(DIRECTORY config launch DESTINATION share/${PROJECT_NAME})

# Topic names/frames/QoS and the dataset class map are installed from their single sources, not copied.
install(
  FILES
    ${CMAKE_CURRENT_SOURCE_DIR}/../../../compatibility/topic_contract.yaml
    ${CMAKE_CURRENT_SOURCE_DIR}/../../../compatibility/qos_profiles.yaml
  DESTINATION share/${PROJECT_NAME}/contract
)
install(
  FILES ${CMAKE_CURRENT_SOURCE_DIR}/../../../ai/datasets/dataset_v0.1/metadata/classes.yaml
  DESTINATION share/${PROJECT_NAME}/datasets/dataset_v0.1
)

install(PROGRAMS scripts/detection_node.py DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_rfdetr_onnx test/test_rfdetr_onnx.py TIMEOUT 60)
  ament_add_pytest_test(test_latest_frame test/test_latest_frame.py TIMEOUT 60)
  ament_add_pytest_test(test_detection_node test/test_detection_node.py TIMEOUT 120)
endif()

ament_package()
