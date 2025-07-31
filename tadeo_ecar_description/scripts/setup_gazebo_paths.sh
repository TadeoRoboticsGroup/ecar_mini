#!/bin/bash

# Script para configurar paths de Gazebo Garden para encontrar STL
echo "Configurando Gazebo Garden para encontrar archivos STL..."

# Obtener el directorio del workspace (autodetección)
if [ -d "/home/rosuser/tadeo-eCar-ws" ]; then
    WORKSPACE_DIR="/home/rosuser/tadeo-eCar-ws"
else
    WORKSPACE_DIR="/home/axioma/ros2/tadeo-eCar-ws"
fi
PACKAGE_SOURCE_DIR="$WORKSPACE_DIR/src/tadeo_ecar_description"

# Configurar variables de entorno para Gazebo Garden
export GZ_SIM_RESOURCE_PATH="$PACKAGE_SOURCE_DIR:${GZ_SIM_RESOURCE_PATH:-}"

# Verificar que los archivos STL existen
echo "Verificando archivos STL..."
if [ -f "$PACKAGE_SOURCE_DIR/meshes/chassis/chasis_base.stl" ]; then
    echo "✅ chasis_base.stl encontrado"
else
    echo "❌ chasis_base.stl NO encontrado en $PACKAGE_SOURCE_DIR/meshes/chassis/"
fi

if [ -f "$PACKAGE_SOURCE_DIR/meshes/chassis/chasis.stl" ]; then
    echo "✅ chasis.stl encontrado"
else
    echo "❌ chasis.stl NO encontrado"
fi

if [ -f "$PACKAGE_SOURCE_DIR/meshes/wheels/wheel.stl" ]; then
    echo "✅ wheel.stl encontrado"
else
    echo "❌ wheel.stl NO encontrado"
fi

if [ -f "$PACKAGE_SOURCE_DIR/meshes/suspension/suspension.stl" ]; then
    echo "✅ suspension.stl encontrado"
else
    echo "❌ suspension.stl NO encontrado"
fi

# Mostrar configuración actual
echo ""
echo "GZ_SIM_RESOURCE_PATH configurado como:"
echo "$GZ_SIM_RESOURCE_PATH"

echo ""
echo "Para usar este script:"
echo "source $PACKAGE_SOURCE_DIR/scripts/setup_gazebo_paths.sh"