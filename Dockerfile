FROM ros:jazzy
RUN apt-get update && apt-get install -y ros-jazzy-demo-nodes-cpp
RUN echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
WORKDIR /ws
ENV RCUTILS_CONSOLE_OUTPUT_FORMAT="[{severity}] [{name}] {message}"
RUN printf '%s\n' 'PS1="\[\e[1;32m\][ROS2] \[\e[1;34m\]\w\[\e[0m\] # "' >> /root/.bashrc
RUN apt-get update && apt-get install -y ros-jazzy-foxglove-bridge
