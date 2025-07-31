cmake_minimum_required(VERSION 3.8)
project(tadeo_ecar_web)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclpy REQUIRED)

# Install directories
install(DIRECTORY
  launch
  scripts
  web
  config
  DESTINATION share/${PROJECT_NAME}/
)

# Install Python scripts
install(PROGRAMS
  scripts/robot_web_bridge.py
  scripts/robot_state_publisher.py
  DESTINATION lib/${PROJECT_NAME}
)

# Install launch files
install(PROGRAMS
  launch/web_interface.launch.py
  launch/web_bridge.launch.py
  DESTINATION share/${PROJECT_NAME}/launch/
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()