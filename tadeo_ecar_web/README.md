# 🌐 fourws_robot_web

Interfaz web optimizada para control remoto del robot 4WS/4WD. Proporciona control completo vía navegador con interfaz simplificada de alto rendimiento.

## ✨ **Características Principales**

- ✅ **Control web completo**: Navegador → robot sin software adicional
- ✅ **Interfaz optimizada**: Sin elementos pesados, máximo rendimiento
- ✅ **Botón de encendido funcional**: Verde cuando activo
- ✅ **Control de velocidad único**: Slider global 0-100%
- ✅ **Joystick virtual responsivo**: Control direccional fluido
- ✅ **Múltiples modos de control**: Omnidireccional, diferencial, etc.
- ✅ **Comunicación tiempo real**: WebSocket bidireccional
- ✅ **Velocidades extremas**: Hasta 50 rad/s (5000% mejora)

## 📦 **Contenido del Paquete**

```
fourws_robot_web/
├── web/
│   ├── index.html              # Interfaz optimizada
│   └── ros2_bridge.js         # Comunicación ROS2
├── scripts/
│   ├── robot_web_bridge.py    # Bridge ROS2-Web
│   └── robot_state_publisher.py # Servidor HTTP/WebSocket
├── launch/
│   ├── web_interface.launch.py # Solo interfaz web
│   └── web_bridge.launch.py   # Completo con simulación
└── README.md                  # Este archivo
```

## 🔧 **Compilar solo este paquete:**

```bash
cd /home/axioma/ros2/proyecto-ros-4wd4ws/ROS2WS
colcon build --packages-select fourws_robot_web
source install/setup.bash
```

## 🚀 **Uso Principal (Recomendado)**

### **Simulación + Interfaz Web Completa:**
```bash
ros2 launch fourws_robot_web web_bridge.launch.py
```

### **Acceso a la interfaz:**
**URL**: http://localhost:8080

## ⚙️ **Comandos Alternativos**

### **Solo interfaz web (robot ya ejecutándose):**
```bash
ros2 launch fourws_robot_web web_interface.launch.py
```

### **Puertos personalizados:**
```bash
ros2 launch fourws_robot_web web_interface.launch.py http_port:=8081 websocket_port:=8766
```

### **Sin RViz2 (mejor rendimiento):**
```bash
ros2 launch fourws_robot_web web_bridge.launch.py use_rviz:=false
```

## 🎮 **Controles de la Interfaz**

### **Panel de Control:**
1. **🟢 Botón ENCENDIDO**: Encender/apagar robot (verde cuando activo)
2. **🎚️ Slider Velocidad**: Control global 0-100%
3. **🕹️ Joystick Virtual**: Control direccional (X/Y)
4. **🔄 Modos de Control**: Omnidireccional, diferencial, etc.

### **Optimizaciones Aplicadas:**
- ❌ **Eliminado**: Feed de cámara (mejor rendimiento)
- ❌ **Eliminado**: Visualización LiDAR en vivo
- ❌ **Eliminado**: Panel de sensores
- ❌ **Eliminado**: Posición de ruedas gráfica
- ❌ **Eliminado**: Botón de conectar inútil

## 📡 **Comunicación**

### **WebSocket**: `ws://localhost:8765`
- **Frecuencia**: 10Hz
- **Latencia**: <50ms típica
- **Datos**: Estado robot, comandos control

### **HTTP Server**: `http://localhost:8080`
- **Archivos estáticos**: HTML, CSS, JS
- **API REST**: Comandos directos

## 🔥 **Rendimiento Optimizado**

### **Velocidades Disponibles:**
- **Slider 0%**: Robot parado
- **Slider 50%**: ~25 rad/s (238 RPM)
- **Slider 100%**: ~50 rad/s (477 RPM) ⚡

### **Cálculo de Velocidad:**
```javascript
// Velocidad real = (joystick * slider * speedFactor)
velocity = (y + x) * 100 * speedFactor
// speedFactor = slider_position / 100
```

## 🛠️ **Dependencias (Auto-instaladas)**

```bash
# Si necesitas instalar manualmente:
sudo apt install ros-humble-rosbridge-suite
pip3 install websockets
```

## 🔧 **Troubleshooting**

### **Si la interfaz no carga:**
```bash
# Verificar puertos
netstat -tulpn | grep 8080
netstat -tulpn | grep 8765

# Reiniciar si es necesario
pkill -f robot_web_bridge
ros2 launch fourws_robot_web web_bridge.launch.py
```

### **Si el robot no responde:**
```bash
# Verificar controladores
ros2 control list_controllers

# Ver topics activos
ros2 topic list | grep controller
```

### **Si las velocidades son muy altas:**
- Usar slider al 20-30% para pruebas
- El robot puede volcar a velocidades máximas
- Siempre probar en área abierta

## 🎯 **Estado Actual**

- ✅ **Interfaz**: Completamente funcional y optimizada
- ✅ **Velocidades**: 5000% mejora implementada
- ✅ **Rendimiento**: Sin elementos pesados
- ✅ **Control**: Responsive y preciso
- ✅ **Compatibilidad**: Todos los navegadores modernos