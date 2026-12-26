FROM ros:jazzy
RUN apt-get update && apt-get install -y ros-jazzy-demo-nodes-cpp
RUN echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
WORKDIR /ws
ENV RCUTILS_CONSOLE_OUTPUT_FORMAT="[{severity}] [{name}] {message}"
RUN printf '%s\n' 'PS1="\[\e[1;32m\][ROS2] \[\e[1;34m\]\w\[\e[0m\] # "' >> /root/.bashrc
RUN apt-get update && apt-get install -y ros-jazzy-foxglove-bridge
RUN apt-get update && apt-get install -y git python3-pip libosmesa6-dev \
 && pip install --break-system-packages mujoco
RUN git clone --depth 1 --filter=blob:none --sparse https://github.com/google-deepmind/mujoco_menagerie.git /opt/menagerie \
 && cd /opt/menagerie && git sparse-checkout set unitree_go2 skydio_x2
ENV MUJOCO_GL=osmesa
