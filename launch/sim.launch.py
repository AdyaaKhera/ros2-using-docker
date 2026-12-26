from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="my_robot", executable="robot_sim",
             namespace="drone", parameters=[{"can_fly": True}]),
        Node(package="my_robot", executable="robot_sim",
             namespace="quadruped", parameters=[{"can_fly": False}]),
        Node(package="my_robot", executable="follower",
             namespace="quadruped", parameters=[{"stop_distance": 0.3}],
             remappings=[("target_pose", "/drone/pose")]),
        Node(package="foxglove_bridge", executable="foxglove_bridge"),
    ])
