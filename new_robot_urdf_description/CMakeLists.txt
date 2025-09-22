cmake_minimum_required(VERSION 3.8)
project(new_robot_urdf_description)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Find required packages
find_package(ament_cmake REQUIRED)
find_package(urdf REQUIRED)
find_package(xacro REQUIRED)
find_package(rclpy REQUIRED)
find_package(rviz2 REQUIRED)


# Install Python modules
install(DIRECTORY
  ${PROJECT_NAME}
  DESTINATION lib/python${PYTHON_VERSION_MAJOR}.${PYTHON_VERSION_MINOR}/site-packages/
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  #the folliwing line skips the linter which checks for copyrights
  set(ament_cmake_copright_FOUND true)
  #the following line skips cpplint (onlyworks in git repo)
  set(ament_cmake_cpplint_FOUND true)
  ament_lint_auto_find_test_dependencies()
endif()


# Install directories with resources
install(DIRECTORY
  launch
  meshes
  urdf
  config
  DESTINATION share/${PROJECT_NAME}
)

ament_package()