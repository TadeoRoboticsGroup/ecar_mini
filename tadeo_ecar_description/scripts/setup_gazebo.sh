#!/bin/bash

# Script para configurar Gazebo Garden y evitar errores de permisos
# Parte del paquete tadeo_ecar_description

echo "🔧 Configurando Gazebo Garden para tadeo_ecar..."

# Crear directorios necesarios para Gazebo Garden
mkdir -p ~/.gz/sim/7
mkdir -p ~/.gz/fuel

# Configurar permisos
chmod 755 ~/.gz
chmod 755 ~/.gz/sim
chmod 755 ~/.gz/sim/7
chmod 755 ~/.gz/fuel

# Verificar instalación de Gazebo Garden
if ! command -v gz &> /dev/null; then
    echo "❌ Gazebo Garden no está instalado"
    echo "💡 Instalar con: sudo apt install gz-garden"
    exit 1
fi

# Verificar versión
GZ_VERSION=$(gz sim --version 2>/dev/null | grep -o "Gazebo.*" | cut -d' ' -f2)
echo "✅ Gazebo Garden versión: $GZ_VERSION"

# Verificar bridge ROS-Gazebo
if ! dpkg -l | grep -q "ros-humble-ros-gz-bridge"; then
    echo "⚠️  ROS-Gazebo bridge no está instalado"
    echo "💡 Instalar con: sudo apt install ros-humble-ros-gz-bridge"
fi

# Configurar variables de entorno
export GZ_SIM_RESOURCE_PATH=$GZ_SIM_RESOURCE_PATH:$(ros2 pkg prefix tadeo_ecar_description)/share/tadeo_ecar_description/worlds

echo "✅ Configuración completada"
echo ""
echo "🚀 Comandos disponibles:"
echo "   ros2 launch tadeo_ecar_description rviz_with_gui.launch.py"
echo "   ros2 launch tadeo_ecar_description gazebo_only.launch.py"
echo "   ros2 launch tadeo_ecar_description complete_simulation.launch.py"