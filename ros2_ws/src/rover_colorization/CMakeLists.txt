cmake_minimum_required(VERSION 3.8)
project(rover_colorization)
find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

ament_python_install_package(${PROJECT_NAME})
install(
  PROGRAMS scripts/hemicolor_gui.py scripts/r17_capture.py scripts/r17_color_yard.py scripts/r17_evaluate.py
           scripts/r17_make_dataset.py scripts/r17_run_yard.sh scripts/hemisphere_tf.py
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_colorization test/test_colorization.py TIMEOUT 300)
  ament_add_pytest_test(test_dense test/test_dense.py TIMEOUT 300)
  ament_add_pytest_test(test_carve test/test_carve.py TIMEOUT 120)
  ament_add_pytest_test(test_hemisphere_tf test/test_hemisphere_tf.py TIMEOUT 60)
endif()

ament_package()
