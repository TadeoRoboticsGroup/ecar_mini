#!/usr/bin/env python3

"""
Robot State Publisher - Servidor HTTP y WebSocket para la interfaz web
Proporciona API REST y WebSocket para comunicación con el frontend
"""

import rclpy
from rclpy.node import Node
import json
import asyncio
import websockets
import threading
import time
from http.server import HTTPServer, SimpleHTTPRequestHandler
import os
import sys
from urllib.parse import urlparse, parse_qs

from robot_web_bridge import RobotWebBridge

class RobotHTTPHandler(SimpleHTTPRequestHandler):
    """Handler HTTP personalizado para servir archivos y API"""
    
    def __init__(self, *args, robot_bridge=None, **kwargs):
        self.robot_bridge = robot_bridge
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Maneja peticiones GET"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/api/robot/state':
            # API para obtener estado del robot
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            if self.robot_bridge:
                state = self.robot_bridge.get_robot_state()
                self.wfile.write(json.dumps(state).encode())
            else:
                self.wfile.write(json.dumps({'error': 'Robot bridge not available'}).encode())
        
        elif parsed_path.path == '/api/robot/topics':
            # API para listar topics disponibles
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            topics = {
                'velocity_cmd': '/forward_velocity_controller/commands',
                'position_cmd': '/forward_position_controller/commands',
                'emergency_stop': '/emergency_stop',
                'robot_mode': '/robot_mode',
                'joint_states': '/joint_states',
                'lidar': '/scan',
                'imu': '/imu/data',
                'battery': '/battery_state'
            }
            self.wfile.write(json.dumps(topics).encode())
        
        else:
            # Servir archivos estáticos
            super().do_GET()
    
    def do_POST(self):
        """Maneja peticiones POST"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/api/robot/command':
            # API para enviar comandos al robot
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                command = json.loads(post_data.decode())
                response = self.process_robot_command(command)
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())
                
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode())
        
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_OPTIONS(self):
        """Maneja peticiones OPTIONS para CORS"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def process_robot_command(self, command):
        """Procesa comandos enviados desde la interfaz web"""
        if not self.robot_bridge:
            return {'success': False, 'error': 'Robot bridge not available'}
        
        try:
            cmd_type = command.get('type')
            
            if cmd_type == 'wheel_control':
                # Control de ruedas
                wheel_data = command.get('data', {})
                self.robot_bridge.send_wheel_commands(wheel_data)
                return {'success': True, 'message': 'Wheel commands sent'}
            
            elif cmd_type == 'emergency_stop':
                # Parada de emergencia
                stop_state = command.get('data', True)
                self.robot_bridge.send_emergency_stop(stop_state)
                return {'success': True, 'message': f'Emergency stop: {stop_state}'}
            
            elif cmd_type == 'set_mode':
                # Cambio de modo
                mode = command.get('data', 'omnidirectional')
                self.robot_bridge.set_robot_mode(mode)
                return {'success': True, 'message': f'Mode set to: {mode}'}
            
            else:
                return {'success': False, 'error': f'Unknown command type: {cmd_type}'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}


class RobotWebSocketServer:
    """Servidor WebSocket para comunicación en tiempo real"""
    
    def __init__(self, robot_bridge, host='localhost', port=8765):
        self.robot_bridge = robot_bridge
        self.host = host
        self.port = port
        self.clients = set()
        
    async def register_client(self, websocket, path):
        """Registra un nuevo cliente WebSocket"""
        self.clients.add(websocket)
        print(f"Cliente WebSocket conectado: {websocket.remote_address}")
        
        try:
            await websocket.wait_closed()
        finally:
            self.clients.remove(websocket)
            print(f"Cliente WebSocket desconectado: {websocket.remote_address}")
    
    async def broadcast_robot_state(self):
        """Envía el estado del robot a todos los clientes conectados"""
        while True:
            if self.clients and self.robot_bridge:
                state = self.robot_bridge.get_robot_state()
                message = json.dumps({
                    'type': 'robot_state',
                    'data': state,
                    'timestamp': time.time()
                })
                
                # Enviar a todos los clientes conectados
                disconnected = set()
                for client in self.clients:
                    try:
                        await client.send(message)
                    except websockets.exceptions.ConnectionClosed:
                        disconnected.add(client)
                
                # Remover clientes desconectados
                self.clients -= disconnected
            
            await asyncio.sleep(0.1)  # 10 Hz
    
    async def start_server(self):
        """Inicia el servidor WebSocket"""
        print(f"Iniciando servidor WebSocket en ws://{self.host}:{self.port}")
        
        # Iniciar servidor WebSocket
        server = await websockets.serve(self.register_client, self.host, self.port)
        
        # Iniciar broadcast de estado
        broadcast_task = asyncio.create_task(self.broadcast_robot_state())
        
        await server.wait_closed()


class RobotStatePublisher(Node):
    """Nodo principal que integra HTTP y WebSocket"""
    
    def __init__(self):
        super().__init__('robot_state_publisher')
        
        # Obtener parámetros
        self.declare_parameter('http_port', 8080)
        self.declare_parameter('websocket_port', 8765)
        self.declare_parameter('web_dir', '')
        
        self.http_port = self.get_parameter('http_port').value
        self.websocket_port = self.get_parameter('websocket_port').value
        self.web_dir = self.get_parameter('web_dir').value
        
        # Inicializar robot bridge
        self.robot_bridge = RobotWebBridge()
        
        # Configurar directorio web
        if not self.web_dir:
            # Usar directorio por defecto del paquete
            package_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.web_dir = os.path.join(package_dir, 'web')
        
        # Cambiar al directorio web para servir archivos
        if os.path.exists(self.web_dir):
            os.chdir(self.web_dir)
            self.get_logger().info(f'Serving web files from: {self.web_dir}')
        else:
            self.get_logger().warn(f'Web directory not found: {self.web_dir}')
        
        # Iniciar servidores
        self.start_servers()
        
        self.get_logger().info('Robot State Publisher initialized')
    
    def start_servers(self):
        """Inicia los servidores HTTP y WebSocket"""
        
        # Crear handler HTTP personalizado con robot_bridge
        def create_handler(*args, **kwargs):
            return RobotHTTPHandler(*args, robot_bridge=self.robot_bridge, **kwargs)
        
        # Servidor HTTP
        http_server = HTTPServer(('', self.http_port), create_handler)
        http_thread = threading.Thread(
            target=http_server.serve_forever,
            daemon=True
        )
        http_thread.start()
        self.get_logger().info(f'HTTP server started on port {self.http_port}')
        
        # Servidor WebSocket
        websocket_server = RobotWebSocketServer(self.robot_bridge, port=self.websocket_port)
        websocket_thread = threading.Thread(
            target=lambda: asyncio.run(websocket_server.start_server()),
            daemon=True
        )
        websocket_thread.start()
        self.get_logger().info(f'WebSocket server started on port {self.websocket_port}')


def main(args=None):
    rclpy.init(args=args)
    
    try:
        publisher = RobotStatePublisher()
        rclpy.spin(publisher)
    
    except KeyboardInterrupt:
        pass
    
    finally:
        if 'publisher' in locals():
            publisher.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()