FROM ros:jazzy
RUN apt-get update && apt-get install -y ros-jazzy-demo-nodes-cpp
RUN echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
WORKDIR /ws