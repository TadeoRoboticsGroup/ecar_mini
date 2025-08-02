# Guía Rápida Docker - ROS2 Humble + Gazebo Garden

- Siempre ejecuta los comandos desde la carpeta donde está el `docker-compose.yml`
- El contenedor guarda los cambios en los volúmenes, no en la imagen
- Para cambios permanentes, modifica el Dockerfile y reconstruye

## 🚀 Comandos Esenciales

### 1. Construir la imagen
```bash
# Construir imagen (primera vez o cuando cambies el Dockerfile)
docker-compose build

# O construir sin cache (si hay problemas)
docker-compose build --no-cache
```

### 2. Levantar el contenedor
```bash
# Iniciar el contenedor
docker-compose up -d

# Ver logs del contenedor
docker-compose logs -f
```

### 3. Entrar al contenedor
```bash
# Entrar al contenedor en ejecución
docker-compose exec ros2_humble bash

# O si prefieres docker directo
docker exec -it ros2_humble_tadeo_ecar bash
```

## 📝 Comandos Útiles Adicionales

```bash
# Ver contenedores activos
docker ps

# Detener el contenedor
docker-compose down

# Detener y eliminar volúmenes (⚠️ borra datos)
docker-compose down -v

# Reiniciar el contenedor
docker-compose restart

# Ver uso de recursos
docker stats
```

## 🔧 Dentro del Contenedor

```bash
# Verificar ROS2
ros2 doctor

# Listar nodos activos
ros2 node list

# Iniciar Gazebo
/start_gazebo.sh

# Compilar workspace
cd ~/tadeo-eCar-ws
colcon build --symlink-install
source install/setup.bash
```

## 🛠️ Solución de Problemas

```bash
# Si no hay display (GUI)
export DISPLAY=:0
xhost +local:docker

# Ver puertos USB disponibles
/monitor_serial.sh

# Limpiar todo y empezar de nuevo
docker-compose down -v
docker system prune -a
docker-compose build --no-cache
docker-compose up -d
```

