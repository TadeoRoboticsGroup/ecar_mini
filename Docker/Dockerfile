# Optimized Dockerfile for tadeo_ecar project
FROM ros:humble-ros-base

# Avoid interactions during installation
ENV DEBIAN_FRONTEND=noninteractive

# Install basic system tools
RUN apt-get update && apt-get install -y \
    curl wget git build-essential cmake nano \
    lsb-release gnupg2 software-properties-common \
    python3-pip python3-dev \
    python3-colcon-common-extensions \
    python3-vcstool \
    && rm -rf /var/lib/apt/lists/*

# Add Gazebo repository
RUN wget https://packages.osrfoundation.org/gazebo.gpg -O /usr/share/keyrings/pkgs-osrf-archive-keyring.gpg && \
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/pkgs-osrf-archive-keyring.gpg] http://packages.osrfoundation.org/gazebo/ubuntu-stable $(lsb_release -cs) main" | tee /etc/apt/sources.list.d/gazebo-stable.list > /dev/null

# Install web interface packages
RUN apt-get update && apt-get install -y \
    ros-humble-rosbridge-suite \
    ros-humble-rosbridge-server \
    ros-humble-rosbridge-library \
    ros-humble-web-video-server \
    && rm -rf /var/lib/apt/lists/*

# Install minimal ROS2 packages needed for tadeo_ecar
RUN apt-get update && apt-get install -y \
    ros-humble-robot-state-publisher \
    ros-humble-joint-state-publisher \
    ros-humble-joint-state-publisher-gui \
    ros-humble-xacro \
    ros-humble-rviz2 \
    ros-humble-rqt \
    ros-humble-rqt-common-plugins \
    && rm -rf /var/lib/apt/lists/*

# Install ros2_control packages
RUN apt-get update && apt-get install -y \
    ros-humble-controller-manager \
    ros-humble-ros2-control \
    ros-humble-ros2-controllers \
    ros-humble-joint-trajectory-controller \
    ros-humble-position-controllers \
    ros-humble-velocity-controllers \
    && rm -rf /var/lib/apt/lists/*

# Install Gazebo Garden and ROS2-Gazebo bridge
RUN apt-get update && apt-get install -y \
    gz-garden \
    ros-humble-ros-gz \
    ros-humble-ros-gz-bridge \
    ros-humble-ros-gz-sim \
    ros-humble-ros-gz-interfaces \
    ros-humble-gz-ros2-control \
    && rm -rf /var/lib/apt/lists/*

# Install minimal OpenGL and rendering support
RUN apt-get update && apt-get install -y \
    mesa-utils \
    libgl1-mesa-glx \
    libgl1-mesa-dri \
    libglu1-mesa \
    x11-apps \
    && rm -rf /var/lib/apt/lists/*

# Install minimal Python packages for development
RUN pip3 install --no-cache-dir \
    transforms3d \
    numpy \
    matplotlib \
    pyyaml \
    websockets

# Create non-root user
RUN useradd -m -s /bin/bash -G dialout,video,audio rosuser && \
    echo "rosuser ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

# Configure environment variables for Gazebo Garden
ENV QT_X11_NO_MITSHM=1
ENV LIBGL_ALWAYS_SOFTWARE=1
ENV GALLIUM_DRIVER=llvmpipe
ENV GZ_VERSION=garden
ENV GZ_SIM_SYSTEM_PLUGIN_PATH=/usr/lib/x86_64-linux-gnu/gz-sim-7/plugins
ENV GZ_GUI_PLUGIN_PATH=/usr/lib/x86_64-linux-gnu/gz-gui-7/plugins
ENV GZ_SIM_RESOURCE_PATH=/usr/share/gz/gz-sim7

# Create workspace structure
WORKDIR /home/rosuser
RUN mkdir -p /home/rosuser/projects && \
    chown -R rosuser:rosuser /home/rosuser

# Switch to rosuser
USER rosuser

# Configure ROS2 environment
RUN echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc && \
    echo "# Source project workspace" >> ~/.bashrc && \
    echo "if [ -f ~/projects/proyecto-ros-4wd4ws/ecar_ws/install/setup.bash ]; then" >> ~/.bashrc && \
    echo "  source ~/projects/proyecto-ros-4wd4ws/ecar_ws/install/setup.bash" >> ~/.bashrc && \
    echo "fi" >> ~/.bashrc && \
    echo "export RMW_IMPLEMENTATION=rmw_fastrtps_cpp" >> ~/.bashrc && \
    echo "export LIBGL_ALWAYS_SOFTWARE=1" >> ~/.bashrc && \
    echo "export GALLIUM_DRIVER=llvmpipe" >> ~/.bashrc && \
    echo "cd ~/projects/proyecto-ros-4wd4ws/ecar_ws" >> ~/.bashrc

# Create Gazebo cache directory
RUN mkdir -p ~/.gz/sim/7 && \
    mkdir -p ~/.gz/fuel

# Create entry point script
USER root
RUN echo '#!/bin/bash' > /ros_entrypoint.sh && \
    echo 'source /opt/ros/humble/setup.bash' >> /ros_entrypoint.sh && \
    echo 'if [ -f "/home/rosuser/projects/proyecto-ros-4wd4ws/ecar_ws/install/setup.bash" ]; then' >> /ros_entrypoint.sh && \
    echo '  source /home/rosuser/projects/proyecto-ros-4wd4ws/ecar_ws/install/setup.bash' >> /ros_entrypoint.sh && \
    echo 'fi' >> /ros_entrypoint.sh && \
    echo 'cd /home/rosuser/projects/proyecto-ros-4wd4ws/ecar_ws' >> /ros_entrypoint.sh && \
    echo 'exec "$@"' >> /ros_entrypoint.sh && \
    chmod +x /ros_entrypoint.sh

# Switch back to rosuser
USER rosuser
WORKDIR /home/rosuser/projects/proyecto-ros-4wd4ws/ecar_ws

ENTRYPOINT ["/ros_entrypoint.sh"]
CMD ["bash"]