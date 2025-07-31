#!/usr/bin/env python3
"""
Script de prueba para el robot Tadeo eCar en Gazebo Garden
Publica comandos de velocidad y monitorea sensores
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan, Imu, Image
from nav_msgs.msg import Odometry
import time


class TadeoECarTest(Node):
    def __init__(self):
        super().__init__('tadeo_ecar_test')
        
        # Publisher para comandos de velocidad
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # Subscribers para sensores
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.imu_sub = self.create_subscription(Imu, '/imu', self.imu_callback, 10)
        self.odom_sub = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        self.image_sub = self.create_subscription(Image, '/camera/image_raw', self.image_callback, 10)
        
        # Variables para monitoreo
        self.last_scan_time = None
        self.last_imu_time = None
        self.last_odom_time = None
        self.last_image_time = None
        
        # Timer para comandos de movimiento
        self.move_timer = self.create_timer(2.0, self.move_robot)
        self.move_state = 0
        
        # Timer para monitoreo
        self.monitor_timer = self.create_timer(5.0, self.print_status)
        
        self.get_logger().info("Tadeo eCar Test Node iniciado")
        self.get_logger().info("Esperando datos de sensores...")

    def scan_callback(self, msg):
        self.last_scan_time = time.time()
        # Encontrar la distancia mínima
        min_distance = min([d for d in msg.ranges if d > 0])
        self.get_logger().info(f"LiDAR: distancia mínima = {min_distance:.2f}m")

    def imu_callback(self, msg):
        self.last_imu_time = time.time()
        # Solo imprimir cada 20 mensajes para no saturar
        if hasattr(self, 'imu_count'):
            self.imu_count += 1
        else:
            self.imu_count = 1
            
        if self.imu_count % 20 == 0:
            ax = msg.linear_acceleration.x
            ay = msg.linear_acceleration.y
            az = msg.linear_acceleration.z
            self.get_logger().info(f"IMU: aceleración = ({ax:.2f}, {ay:.2f}, {az:.2f})")

    def odom_callback(self, msg):
        self.last_odom_time = time.time()
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        self.get_logger().info(f"Odometría: posición = ({x:.2f}, {y:.2f})")

    def image_callback(self, msg):
        self.last_image_time = time.time()
        if hasattr(self, 'image_count'):
            self.image_count += 1
        else:
            self.image_count = 1
            
        if self.image_count % 30 == 0:
            self.get_logger().info(f"Cámara: imagen {msg.width}x{msg.height}, formato {msg.encoding}")

    def move_robot(self):
        """Envía comandos de movimiento al robot"""
        cmd = Twist()
        
        if self.move_state == 0:
            # Mover hacia adelante
            cmd.linear.x = 1.0
            cmd.angular.z = 0.0
            self.get_logger().info("Comando: Mover hacia adelante")
        elif self.move_state == 1:
            # Parar
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0
            self.get_logger().info("Comando: Parar")
        elif self.move_state == 2:
            # Girar
            cmd.linear.x = 0.0
            cmd.angular.z = 0.5
            self.get_logger().info("Comando: Girar")
        elif self.move_state == 3:
            # Mover hacia atrás
            cmd.linear.x = -0.5
            cmd.angular.z = 0.0
            self.get_logger().info("Comando: Mover hacia atrás")
        
        self.cmd_vel_pub.publish(cmd)
        self.move_state = (self.move_state + 1) % 4

    def print_status(self):
        """Imprime el estado de los sensores"""
        current_time = time.time()
        self.get_logger().info("=== ESTADO DE SENSORES ===")
        
        if self.last_scan_time:
            age = current_time - self.last_scan_time
            self.get_logger().info(f"LiDAR: OK (último mensaje hace {age:.1f}s)")
        else:
            self.get_logger().warn("LiDAR: NO HAY DATOS")
            
        if self.last_imu_time:
            age = current_time - self.last_imu_time
            self.get_logger().info(f"IMU: OK (último mensaje hace {age:.1f}s)")
        else:
            self.get_logger().warn("IMU: NO HAY DATOS")
            
        if self.last_odom_time:
            age = current_time - self.last_odom_time
            self.get_logger().info(f"Odometría: OK (último mensaje hace {age:.1f}s)")
        else:
            self.get_logger().warn("Odometría: NO HAY DATOS")
            
        if self.last_image_time:
            age = current_time - self.last_image_time
            self.get_logger().info(f"Cámara: OK (último mensaje hace {age:.1f}s)")
        else:
            self.get_logger().warn("Cámara: NO HAY DATOS")
        
        self.get_logger().info("========================")


def main(args=None):
    rclpy.init(args=args)
    node = TadeoECarTest()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Deteniendo test...")
    finally:
        # Parar el robot antes de cerrar
        cmd = Twist()
        node.cmd_vel_pub.publish(cmd)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()