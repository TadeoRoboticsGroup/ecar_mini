#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """
    Launch file completo que incluye la simulación del robot y la interfaz web.
    """
    
    # Package directories
    bringup_pkg = get_package_share_directory('fourws_robot_bringup')
    web_pkg = get_package_share_directory('fourws_robot_web')
    
    # Launch arguments
    use_rviz_arg = DeclareLaunchArgument(
        'use_rviz',
        default_value='false',
        description='Usar RViz2 (false por defecto para web interface)'
    )
    
    http_port_arg = DeclareLaunchArgument(
        'http_port',
        default_value='8080',
        description='Puerto para el servidor HTTP'
    )
    
    websocket_port_arg = DeclareLaunchArgument(
        'websocket_port',
        default_value='8765', 
        description='Puerto para el servidor WebSocket'
    )
    
    # Include robot simulation
    robot_simulation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(bringup_pkg, 'launch', 'gazebo.launch.py')
        ]),
        launch_arguments={
            'use_rviz': LaunchConfiguration('use_rviz')
        }.items()
    )
    
    # Include web interface
    web_interface = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(web_pkg, 'launch', 'web_interface.launch.py')
        ]),
        launch_arguments={
            'http_port': LaunchConfiguration('http_port'),
            'websocket_port': LaunchConfiguration('websocket_port')
        }.items()
    )
    
    return LaunchDescription([
        use_rviz_arg,
        http_port_arg,
        websocket_port_arg,
        robot_simulation,
        web_interface
    ])