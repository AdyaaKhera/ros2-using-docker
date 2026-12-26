from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="my_robot", executable="counter",
             namespace="drone", output="screen"),
        Node(package="my_robot", executable="counter",
             namespace="quadruped", output="screen"),
        Node(package="my_robot", executable="listener",
             namespace="quadruped", output="screen",
             remappings=[("chatter", "/drone/chatter")]),
        Node(package="my_robot", executable="listener",
             namespace="drone", output="screen",
             remappings=[("chatter", "/quadruped/chatter")]),
    ])
