# Tadeo eCar - Robot Autónomo 4WD4WS

Robot autónomo con tracción y dirección en las 4 ruedas (4-wheel drive, 4-wheel steering) desarrollado en ROS2 Humble con Gazebo Ignition.

## 🚗 Características del Robot

- **Tipo:** 4WD4WS (tracción y dirección en 4 ruedas)
- **Sensores:** LiDAR, Cámara RGB, IMU
- **Modelos:** STL personalizados para chasis, ruedas y suspensión
- **Simulación:** Gazebo Garden
- **Visualización:** RViz2

## 📁 Estructura del Paquete

```
tadeo_ecar_description/
├── launch/                         # Archivos de lanzamiento
│   ├── rviz_display.launch.py         # RViz + Robot State Publisher GUI
│   ├── gazebo_garden.launch.py        # Gazebo Garden con modelo y sensores
│   └── complete_simulation.launch.py  # RViz + Gazebo completo
├── urdf/                           # Descripción URDF del robot
│   ├── tadeo_ecar.urdf.xacro          # Archivo principal
│   ├── tadeo_ecar_base.xacro          # Chasis y sensores
│   ├── tadeo_ecar_wheels.xacro        # Ruedas y suspensión
│   ├── materials.xacro                # Materiales visuales
│   └── gazebo_ignition.xacro          # Plugins para Gazebo
├── meshes/                         # Modelos STL 3D
│   ├── chassis/                       # Archivos STL del chasis
│   ├── wheels/                        # Archivos STL de ruedas
│   └── suspension/                    # Archivos STL de suspensión
├── scripts/                        # Scripts de utilidad
│   ├── setup_gazebo.sh                # Configuración automática de Gazebo
│   └── test_robot.py                   # Script de prueba del robot
├── rviz/                           # Configuraciones RViz
├── worlds/                         # Mundos de simulación
└── config/                         # Archivos de configuración
```

## 🚀 Comandos de Lanzamiento

### 1. RViz + Robot State Publisher GUI
**Visualización del robot con control manual de articulaciones**
```bash
ros2 launch tadeo_ecar_description rviz_display.launch.py
```
- ✅ Visualización 3D con modelos STL
- ✅ Control GUI para mover articulaciones
- ✅ Ideal para desarrollo y depuración del modelo

### 2. Solo Gazebo Garden con Sensores

**Gazebo Garden con modelo del robot y todos los sensores activos**
```bash
ros2 launch tadeo_ecar_description gazebo_garden.launch.py
```

- ✅ Gazebo Garden (gz-sim)
- ✅ Robot con física realista
- ✅ Sensores activos (LiDAR, Cámara, IMU, Odometría)
- ✅ Bridges ROS-Gazebo configurados
- ✅ Mundo de prueba con obstáculos

**Comandos para mover el robot en Gazebo:**
```bash
# Mover hacia adelante
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.5, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'

# Rotar en su lugar
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.5}}'

# Detener el robot
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

### 3. Simulación Completa
**Gazebo + RViz para visualización completa de sensores**
```bash
ros2 launch tadeo_ecar_description complete_simulation.launch.py
```
- ✅ Gazebo Garden con GUI
- ✅ RViz2 con visualización de sensores
- ✅ Sincronización perfecta entre ambos
- ✅ Listo para navegación autónoma

**Comandos para mover el robot en simulación:**
```bash
# Mover hacia adelante despacio
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'

# Mover en círculo
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.3}}'

# Retroceder
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist '{linear: {x: -0.2, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

## 🔗 Tópicos ROS2 Disponibles

### Control del Robot
- **`/cmd_vel`** - Comandos de velocidad (geometry_msgs/msg/Twist)
- **`/odom`** - Odometría del robot (nav_msgs/msg/Odometry)

### Sensores
- **`/scan`** - Datos del LiDAR (sensor_msgs/msg/LaserScan)
- **`/camera`** - Imagen de la cámara RGB (sensor_msgs/msg/Image)
- **`/camera_info`** - Información de la cámara (sensor_msgs/msg/CameraInfo)
- **`/imu`** - Datos del IMU (sensor_msgs/msg/Imu)

### Estado del Robot
- **`/joint_states`** - Estados de las articulaciones (sensor_msgs/msg/JointState)
- **`/tf`** - Transformaciones (tf2_msgs/msg/TFMessage)
- **`/robot_description`** - Descripción URDF (std_msgs/msg/String)

## 🤖 Especificaciones Técnicas

### Dimensiones del Vehículo
- **Distancia entre ejes:** 1.058m
- **Ancho de vía:** 0.55m
- **Chasis:** 1.2m × 0.8m × 0.4m
- **Radio de ruedas:** 0.1m

### Configuración de Sensores
- **LiDAR:** Posición frontal (0.6m, 0m, altura_chasis)
  - Rango: 0.08m - 10.0m
  - Resolución: 720 muestras
  - Frecuencia: 10Hz
- **Cámara RGB:** Posición frontal (0.476m, 0m, altura_superior)
  - Resolución: 800×600
  - Campo de visión: 80°
  - Frecuencia: 30Hz
- **IMU:** Centro del chasis
  - Acelerómetro y giroscopio
  - Frecuencia: 100Hz

### Articulaciones
- **4 articulaciones de dirección:** front/rear_left/right_suspension_joint
- **4 articulaciones de tracción:** front/rear_left/right_wheel_joint
- **Tipo de control:** Diferencial en ruedas traseras

## 🛠️ Instalación y Compilación

### Configuración inicial (importante para evitar errores)
```bash
# Ejecutar script de configuración
cd ~/tadeo-eCar-ws/src/tadeo_ecar_description/scripts
./setup_gazebo.sh
```

### Compilar solo este paquete
```bash
cd ~/tadeo-eCar-ws
colcon build --packages-select tadeo_ecar_description
source install/setup.bash
```

### Verificar instalación
```bash
ros2 pkg list | grep tadeo_ecar_description
ros2 launch tadeo_ecar_description --show-args
```

## 🔄 Compatibilidad con Gazebo

### Migración de Ignition a Garden
Este paquete usa **Gazebo Garden** (comando `gz sim`) en lugar de **Gazebo Ignition** (comando `ign gazebo`):

| Versión | Comando | Directorio Config | Compatible con |
|---------|---------|------------------|----------------|
| Ignition Gazebo | `ign gazebo` | `~/.ignition/gazebo/6` | ROS2 Galactic/Humble (antiguo) |
| Gazebo Garden | `gz sim` | `~/.gz/sim/7` | ROS2 Humble (actual) |

### Opciones de Launch
- **Con GUI**: Para desarrollo en desktop con visualización
- **Headless**: Para containers Docker sin GUI
- **Simple**: Para debugging con configuración mínima

## ✨ Buenas Prácticas Implementadas

### Código Sin Duplicación
- **Funciones internas**: Cada launch file tiene funciones helper para evitar duplicación
- **Consistencia**: Mismos parámetros y configuraciones en todos los launches
- **Mantenibilidad**: Código limpio y bien estructurado

### Gestión de Errores
- **Configuración automática**: Script `setup_gazebo.sh` para evitar errores de permisos
- **Validación de dependencias**: Verificación automática de paquetes necesarios
- **Variables de entorno**: Configuración automática de paths de Gazebo

### Estructura Limpia
- **Archivos eliminados**: Backup y archivos de prueba innecesarios
- **Nomenclatura clara**: Nombres descriptivos para cada launch file
- **Documentación completa**: README con ejemplos prácticos

## 🔧 Configuración para Navegación Autónoma

### Script de Prueba del Robot
```bash
# Terminal 1: Lanzar Gazebo Garden
ros2 launch tadeo_ecar_description gazebo_garden.launch.py

# Terminal 2: Ejecutar script de prueba
ros2 run tadeo_ecar_description test_robot.py
```

### Paquetes Adicionales Requeridos
```bash
sudo apt install ros-humble-nav2-bringup ros-humble-slam-toolbox ros-humble-robot-localization
```

### Uso con Nav2
```bash
# Terminal 1: Simulación con Gazebo Garden
ros2 launch tadeo_ecar_description gazebo_garden.launch.py

# Terminal 2: SLAM (ejemplo)
ros2 launch slam_toolbox online_async_launch.py

# Terminal 3: Navegación (ejemplo)
ros2 launch nav2_bringup navigation_launch.py
```

## 🐛 Solución de Problemas

### Errores de permisos en Gazebo (SOLUCIONADO)
**Problema:** Error "Permission denied" en directorios de Gazebo

**Solución 1 - Usar launch sin GUI (recomendado para Docker):**
```bash
ros2 launch tadeo_ecar_description gazebo_headless.launch.py
```

**Solución 2 - Configuración automática:**
```bash
cd ~/tadeo-eCar-ws/src/tadeo_ecar_description/scripts
./setup_gazebo.sh
```

**Solución 3 - Manual:**
```bash
mkdir -p ~/.gz/sim/7
chmod 755 ~/.gz ~/.gz/sim ~/.gz/sim/7
```

### Los modelos STL no se cargan
```bash
# Limpiar y reconstruir
cd ~/tadeo-eCar-ws
rm -rf build log install
colcon build --packages-select tadeo_ecar_description --symlink-install
source install/setup.bash
```

### Gazebo no muestra el robot
1. Ejecutar configuración inicial:
   ```bash
   ./scripts/setup_gazebo.sh
   ```
2. Verificar instalación de Gazebo Ignition:
   ```bash
   ign gazebo --version
   ```
3. Comprobar los bridges ROS-Gazebo:
   ```bash
   ros2 topic list | grep -E "(cmd_vel|odom|scan)"
   ```

### Los sensores no aparecen en RViz
1. Agregar displays manualmente:
   - **LaserScan** para el LiDAR (topic: `/scan`)
   - **Image** para la cámara (topic: `/camera`)
   - **RobotModel** para el modelo 3D
2. Verificar tópicos activos:
   ```bash
   ros2 topic echo /scan --once
   ros2 topic echo /camera --once
   ```

### Error de transformaciones
```bash
# Verificar TF tree
ros2 run tf2_tools view_frames
evince frames.pdf

# Monitorear transformaciones
ros2 run tf2_ros tf2_echo base_footprint base_link
```

## 📊 Monitoreo y Depuración

### Verificar el estado del robot
```bash
# Ver todos los tópicos
ros2 topic list

# Monitorear la odometría
ros2 topic echo /odom

# Ver el estado de las articulaciones
ros2 topic echo /joint_states

# Verificar los datos del LiDAR
ros2 topic echo /scan
```

### Herramientas útiles
```bash
# Graph de nodos ROS
rqt_graph

# Monitor de tópicos
rqt_topic

# Visualizador de imágenes
rqt_image_view
```

---

**Desarrollado por:** Semillero de Robótica - Fundación Universitaria San Mateo  
**ROS2:** Humble  
**Simulador:** Gazebo Garden  
**Licencia:** MIT

### 📞 Soporte y Contacto
- **Email:** ing.marioalvarezvallejo@gmail.com
- **GitHub:** [TadeoRoboticsGroup](https://github.com/TadeoRoboticsGroup)
- **Issues:** [Reportar Problemas](https://github.com/TadeoRoboticsGroup/tadeo-eCar-ws/issues)
- **Web:** [Semillero de Robótica](https://tadeoroboticsgroup.github.io/TadeoRoboticsGroup/)