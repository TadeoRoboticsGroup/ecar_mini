#!/bin/bash

# Comandos rápidos para el robot 4WS
# Uso: ./quick_commands.sh [comando]

case $1 in
    "forward")
        echo "Moving forward..."
        ros2 topic pub --once /forward_velocity_controller/commands std_msgs/msg/Float64MultiArray "data: [2.0, 2.0, 2.0, 2.0]"
        ;;
    "backward")
        echo "Moving backward..."
        ros2 topic pub --once /forward_velocity_controller/commands std_msgs/msg/Float64MultiArray "data: [-2.0, -2.0, -2.0, -2.0]"
        ;;
    "left")
        echo "Turning left..."
        ros2 topic pub --once /forward_position_controller/commands std_msgs/msg/Float64MultiArray "data: [0.5, 0.5, -0.5, -0.5]"
        ;;
    "right")
        echo "Turning right..."
        ros2 topic pub --once /forward_position_controller/commands std_msgs/msg/Float64MultiArray "data: [-0.5, -0.5, 0.5, 0.5]"
        ;;
    "stop")
        echo "Stopping robot..."
        ros2 topic pub --once /forward_velocity_controller/commands std_msgs/msg/Float64MultiArray "data: [0.0, 0.0, 0.0, 0.0]"
        ros2 topic pub --once /forward_position_controller/commands std_msgs/msg/Float64MultiArray "data: [0.0, 0.0, 0.0, 0.0]"
        ;;
    "crab")
        echo "Crab walk mode..."
        ros2 topic pub --once /forward_position_controller/commands std_msgs/msg/Float64MultiArray "data: [1.57, 1.57, 1.57, 1.57]"
        sleep 1
        ros2 topic pub --once /forward_velocity_controller/commands std_msgs/msg/Float64MultiArray "data: [1.0, 1.0, 1.0, 1.0]"
        ;;
    "status")
        echo "Robot status:"
        echo "- Nodes: $(ros2 node list | wc -l) active"
        echo "- Topics: $(ros2 topic list | wc -l) available"
        echo "- Controllers:"
        ros2 control list_controllers 2>/dev/null || echo "  Controller manager not accessible"
        ;;
    *)
        echo "Usage: $0 [command]"
        echo "Commands:"
        echo "  forward   - Move forward"
        echo "  backward  - Move backward"
        echo "  left      - Turn left"
        echo "  right     - Turn right"
        echo "  stop      - Stop robot"
        echo "  crab      - Crab walk mode"
        echo "  status    - Show robot status"
        ;;
esac