from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="my_robot", executable="mujoco_sim", output="screen"),
        Node(package="my_robot", executable="camera", output="screen"),
        Node(package="my_robot", executable="follower",
             namespace="quadruped", parameters=[{"stop_distance": 0.5}],
             remappings=[("target_pose", "/drone/pose")]),
        Node(package="foxglove_bridge", executable="foxglove_bridge"),
    ])
