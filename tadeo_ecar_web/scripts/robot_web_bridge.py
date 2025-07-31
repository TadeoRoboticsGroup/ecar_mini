#!/usr/bin/env python3

"""
Robot Web Bridge - Puente entre la interfaz web y ROS2
Maneja la comunicación bidireccional entre el frontend web y los topics ROS2
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

import json
import math
import time
from threading import Thread

# ROS2 Messages
from std_msgs.msg import Float64MultiArray, Bool, String
from sensor_msgs.msg import LaserScan, JointState, Imu, BatteryState
from geometry_msgs.msg import Twist
from tf2_msgs.msg import TFMessage

class RobotWebBridge(Node):
    def __init__(self):
        super().__init__('robot_web_bridge')
        
        # Estado del robot
        self.robot_state = {
            'emergency_stop': False,
            'connection_status': False,
            'battery_level': 85.0,
            'speed': 0.0,
            'heading': 0.0,
            'imu': {'roll': 0.0, 'pitch': 0.0, 'yaw': 0.0},
            'encoders': {'fl': 0, 'fr': 0, 'bl': 0, 'br': 0},
            'wheel_positions': {
                'fl': {'angle': 0.0, 'power': 0.0},
                'fr': {'angle': 0.0, 'power': 0.0},
                'bl': {'angle': 0.0, 'power': 0.0},
                'br': {'angle': 0.0, 'power': 0.0}
            },
            'lidar_data': [],
            'current_mode': 'omnidirectional'
        }
        
        # QoS profiles
        sensor_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            depth=10
        )
        
        control_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            depth=10
        )

        # Publishers - Comando de control
        self.velocity_cmd_pub = self.create_publisher(
            Float64MultiArray, 
            '/forward_velocity_controller/commands', 
            control_qos
        )
        
        self.position_cmd_pub = self.create_publisher(
            Float64MultiArray, 
            '/forward_position_controller/commands', 
            control_qos
        )
        
        self.emergency_stop_pub = self.create_publisher(
            Bool, 
            '/emergency_stop', 
            control_qos
        )
        
        self.robot_mode_pub = self.create_publisher(
            String, 
            '/robot_mode', 
            control_qos
        )

        # Subscribers - Estado del robot
        self.joint_state_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            sensor_qos
        )
        
        self.lidar_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.lidar_callback,
            sensor_qos
        )
        
        self.imu_sub = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            sensor_qos
        )
        
        self.battery_sub = self.create_subscription(
            BatteryState,
            '/battery_state',
            self.battery_callback,
            sensor_qos
        )

        # Timer para publicar estado
        self.state_timer = self.create_timer(0.1, self.publish_robot_state)
        
        self.get_logger().info('Robot Web Bridge initialized')

    def joint_state_callback(self, msg):
        """Callback para estados de articulaciones"""
        try:
            # Mapear joints a ruedas
            wheel_mapping = {
                'fl_wheel_joint': 'fl',
                'fr_wheel_joint': 'fr', 
                'rl_wheel_joint': 'bl',
                'rr_wheel_joint': 'br'
            }
            
            steering_mapping = {
                'fl_steering_joint': 'fl',
                'fr_steering_joint': 'fr',
                'rl_steering_joint': 'bl', 
                'rr_steering_joint': 'br'
            }
            
            for i, name in enumerate(msg.name):
                if name in wheel_mapping:
                    wheel = wheel_mapping[name]
                    # Velocidad de rueda (rad/s a RPM)
                    rpm = msg.velocity[i] * 60 / (2 * math.pi) if i < len(msg.velocity) else 0
                    self.robot_state['wheel_positions'][wheel]['power'] = rpm
                    
                    # Posición para encoders
                    self.robot_state['encoders'][wheel] = int(msg.position[i] * 100) if i < len(msg.position) else 0
                    
                elif name in steering_mapping:
                    wheel = steering_mapping[name]
                    # Ángulo de dirección (rad a grados)
                    angle_deg = math.degrees(msg.position[i]) if i < len(msg.position) else 0
                    self.robot_state['wheel_positions'][wheel]['angle'] = angle_deg
                    
        except Exception as e:
            self.get_logger().warn(f'Error in joint_state_callback: {e}')

    def lidar_callback(self, msg):
        """Callback para datos LiDAR"""
        try:
            # Convertir datos LiDAR a formato web
            ranges = list(msg.ranges)
            # Filtrar valores infinitos y fuera de rango
            processed_ranges = []
            for r in ranges:
                if math.isinf(r) or math.isnan(r):
                    processed_ranges.append(msg.range_max)
                else:
                    processed_ranges.append(min(r, msg.range_max))
            
            self.robot_state['lidar_data'] = processed_ranges
            
        except Exception as e:
            self.get_logger().warn(f'Error in lidar_callback: {e}')

    def imu_callback(self, msg):
        """Callback para datos IMU"""
        try:
            # Convertir quaternion a euler
            orientation = msg.orientation
            
            # Conversión simple quaternion a euler (roll, pitch, yaw)
            sinr_cosp = 2 * (orientation.w * orientation.x + orientation.y * orientation.z)
            cosr_cosp = 1 - 2 * (orientation.x * orientation.x + orientation.y * orientation.y)
            roll = math.atan2(sinr_cosp, cosr_cosp)

            sinp = 2 * (orientation.w * orientation.y - orientation.z * orientation.x)
            pitch = math.asin(max(-1, min(1, sinp)))

            siny_cosp = 2 * (orientation.w * orientation.z + orientation.x * orientation.y)
            cosy_cosp = 1 - 2 * (orientation.y * orientation.y + orientation.z * orientation.z)
            yaw = math.atan2(siny_cosp, cosy_cosp)

            self.robot_state['imu']['roll'] = math.degrees(roll)
            self.robot_state['imu']['pitch'] = math.degrees(pitch)
            self.robot_state['imu']['yaw'] = math.degrees(yaw)
            self.robot_state['heading'] = math.degrees(yaw)
            
        except Exception as e:
            self.get_logger().warn(f'Error in imu_callback: {e}')

    def battery_callback(self, msg):
        """Callback para estado de batería"""
        try:
            # Convertir voltaje a porcentaje (ajustar según batería específica)
            voltage = msg.voltage
            # Ejemplo: 12V nominal, 10.5V mín, 13.2V máx
            min_voltage = 10.5
            max_voltage = 13.2
            percentage = ((voltage - min_voltage) / (max_voltage - min_voltage)) * 100
            self.robot_state['battery_level'] = max(0, min(100, percentage))
            
        except Exception as e:
            self.get_logger().warn(f'Error in battery_callback: {e}')

    def publish_robot_state(self):
        """Publica el estado del robot para la interfaz web"""
        # Este método se puede usar para logging o debug
        # El estado se accede directamente desde self.robot_state
        pass

    def send_wheel_commands(self, wheel_data):
        """Envía comandos a las ruedas del robot"""
        try:
            # Extraer velocidades y posiciones
            velocities = [
                wheel_data['fl']['power'] / 100.0,  # Convertir porcentaje a factor
                wheel_data['fr']['power'] / 100.0,
                wheel_data['bl']['power'] / 100.0,
                wheel_data['br']['power'] / 100.0
            ]
            
            positions = [
                math.radians(wheel_data['fl']['angle']),  # Convertir grados a radianes
                math.radians(wheel_data['fr']['angle']),
                math.radians(wheel_data['bl']['angle']),
                math.radians(wheel_data['br']['angle'])
            ]
            
            # Publicar comandos
            velocity_msg = Float64MultiArray()
            velocity_msg.data = velocities
            self.velocity_cmd_pub.publish(velocity_msg)
            
            position_msg = Float64MultiArray()
            position_msg.data = positions
            self.position_cmd_pub.publish(position_msg)
            
            self.get_logger().debug(f'Sent wheel commands: vel={velocities}, pos={positions}')
            
        except Exception as e:
            self.get_logger().error(f'Error sending wheel commands: {e}')

    def send_emergency_stop(self, stop_state):
        """Envía comando de parada de emergencia"""
        try:
            msg = Bool()
            msg.data = stop_state
            self.emergency_stop_pub.publish(msg)
            self.robot_state['emergency_stop'] = stop_state
            
            self.get_logger().info(f'Emergency stop: {stop_state}')
            
        except Exception as e:
            self.get_logger().error(f'Error sending emergency stop: {e}')

    def set_robot_mode(self, mode):
        """Establece el modo de control del robot"""
        try:
            msg = String()
            msg.data = mode
            self.robot_mode_pub.publish(msg)
            self.robot_state['current_mode'] = mode
            
            self.get_logger().info(f'Robot mode set to: {mode}')
            
        except Exception as e:
            self.get_logger().error(f'Error setting robot mode: {e}')

    def get_robot_state(self):
        """Devuelve el estado actual del robot"""
        return self.robot_state.copy()


def main(args=None):
    rclpy.init(args=args)
    
    try:
        robot_bridge = RobotWebBridge()
        rclpy.spin(robot_bridge)
    
    except KeyboardInterrupt:
        pass
    
    finally:
        if 'robot_bridge' in locals():
            robot_bridge.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()