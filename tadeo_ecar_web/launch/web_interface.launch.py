#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """
    Launch file para la interfaz web del robot 4WS.
    Inicia el servidor HTTP, WebSocket y el bridge ROS2.
    """
    
    # Package directory
    pkg_dir = get_package_share_directory('fourws_robot_web')
    web_dir = os.path.join(pkg_dir, 'web')
    
    # Launch arguments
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
    
    web_dir_arg = DeclareLaunchArgument(
        'web_dir',
        default_value=web_dir,
        description='Directorio de archivos web'
    )
    
    # Robot State Publisher (HTTP + WebSocket server)
    robot_state_publisher = Node(
        package='fourws_robot_web',
        executable='robot_state_publisher.py',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'http_port': LaunchConfiguration('http_port'),
            'websocket_port': LaunchConfiguration('websocket_port'),
            'web_dir': LaunchConfiguration('web_dir')
        }]
    )
    
    return LaunchDescription([
        http_port_arg,
        websocket_port_arg,
        web_dir_arg,
        robot_state_publisher
    ])