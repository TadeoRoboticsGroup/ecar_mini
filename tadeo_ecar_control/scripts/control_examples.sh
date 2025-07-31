#!/bin/bash

# Script con ejemplos de control para el robot 4WS
# Ejecutar después de lanzar gazebo.launch.py

echo "🤖 Ejemplos de Control para Robot 4WS"
echo "======================================"
echo ""

function show_menu() {
    echo "Selecciona una acción:"
    echo "1) Mover hacia adelante"
    echo "2) Mover hacia atrás"
    echo "3) Girar a la izquierda"
    echo "4) Girar a la derecha"
    echo "5) Movimiento lateral (como cangrejo)"
    echo "6) Parar robot"
    echo "7) Mostrar tópicos disponibles"
    echo "8) Mostrar estado de articulaciones"
    echo "9) Mostrar datos del LIDAR"
    echo "0) Salir"
    echo ""
}

function move_forward() {
    echo "🔄 Moviendo hacia adelante..."
    ros2 topic pub --once /forward_velocity_controller/commands std_msgs/msg/Float64MultiArray "data: [2.0, 2.0, 2.0, 2.0]"
}

function move_backward() {
    echo "🔄 Moviendo hacia atrás..."
    ros2 topic pub --once /forward_velocity_controller/commands std_msgs/msg/Float64MultiArray "data: [-2.0, -2.0, -2.0, -2.0]"
}

function turn_left() {
    echo "🔄 Girando a la izquierda..."
    # Girar ruedas de dirección hacia la izquierda
    ros2 topic pub --once /forward_position_controller/commands std_msgs/msg/Float64MultiArray "data: [0.5, 0.5, -0.5, -0.5]"
    sleep 1
    # Aplicar velocidad para el giro
    ros2 topic pub --once /forward_velocity_controller/commands std_msgs/msg/Float64MultiArray "data: [1.5, 1.5, 1.5, 1.5]"
}

function turn_right() {
    echo "🔄 Girando a la derecha..."
    # Girar ruedas de dirección hacia la derecha
    ros2 topic pub --once /forward_position_controller/commands std_msgs/msg/Float64MultiArray "data: [-0.5, -0.5, 0.5, 0.5]"
    sleep 1
    # Aplicar velocidad para el giro
    ros2 topic pub --once /forward_velocity_controller/commands std_msgs/msg/Float64MultiArray "data: [1.5, 1.5, 1.5, 1.5]"
}

function crab_walk() {
    echo "🦀 Movimiento lateral (como cangrejo)..."
    # Orientar todas las ruedas perpendiculares
    ros2 topic pub --once /forward_position_controller/commands std_msgs/msg/Float64MultiArray "data: [1.57, 1.57, 1.57, 1.57]"
    sleep 2
    # Mover lateralmente
    ros2 topic pub --once /forward_velocity_controller/commands std_msgs/msg/Float64MultiArray "data: [1.0, 1.0, 1.0, 1.0]"
}

function stop_robot() {
    echo "🛑 Deteniendo robot..."
    ros2 topic pub --once /forward_velocity_controller/commands std_msgs/msg/Float64MultiArray "data: [0.0, 0.0, 0.0, 0.0]"
    ros2 topic pub --once /forward_position_controller/commands std_msgs/msg/Float64MultiArray "data: [0.0, 0.0, 0.0, 0.0]"
}

function show_topics() {
    echo "📡 Tópicos disponibles:"
    ros2 topic list | grep -E "(velocity|position|joint|scan)"
}

function show_joint_states() {
    echo "🔗 Estado actual de articulaciones:"
    timeout 3 ros2 topic echo /joint_states --once
}

function show_lidar_data() {
    echo "📡 Datos del LIDAR (primeros 10 puntos):"
    timeout 3 ros2 topic echo /scan --once | head -20
}

# Verificar que ROS2 esté corriendo
if ! ros2 node list &> /dev/null; then
    echo "❌ Error: ROS2 no está corriendo o no hay nodos activos."
    echo "   Primero ejecuta: ros2 launch fourws_robot_bringup gazebo.launch.py"
    exit 1
fi

echo "✅ Robot 4WS detectado. Controladores disponibles:"
echo "   - Velocidad: /forward_velocity_controller/commands"
echo "   - Dirección: /forward_position_controller/commands"
echo ""

# Menu interactivo
while true; do
    show_menu
    read -p "Opción: " choice
    
    case $choice in
        1) move_forward ;;
        2) move_backward ;;
        3) turn_left ;;
        4) turn_right ;;
        5) crab_walk ;;
        6) stop_robot ;;
        7) show_topics ;;
        8) show_joint_states ;;
        9) show_lidar_data ;;
        0) echo "👋 ¡Hasta luego!"; break ;;
        *) echo "❌ Opción inválida" ;;
    esac
    
    echo ""
    read -p "Presiona Enter para continuar..."
    echo ""
done