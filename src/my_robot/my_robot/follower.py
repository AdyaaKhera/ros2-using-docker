import math

import rclpy
from geometry_msgs.msg import PoseStamped, Twist
from rclpy.node import Node


class Follower(Node):
    def __init__(self):
        super().__init__("follower")
        self.stop_distance = self.declare_parameter("stop_distance", 0.3).value
        self.me = None
        self.target = None
        self.create_subscription(PoseStamped, "pose", self.on_pose, 10)
        self.create_subscription(PoseStamped, "target_pose", self.on_target, 10)
        self.publisher = self.create_publisher(Twist, "cmd_vel", 10)
        self.create_timer(0.1, self.steer)

    def on_pose(self, msg):
        self.me = msg.pose

    def on_target(self, msg):
        self.target = msg.pose

    def steer(self):
        if self.me is None or self.target is None:
            return

        dx = self.target.position.x - self.me.position.x
        dy = self.target.position.y - self.me.position.y
        distance = math.hypot(dx, dy)

        cmd = Twist()
        if distance > self.stop_distance:
            yaw = 2 * math.atan2(self.me.orientation.z, self.me.orientation.w)
            error = math.atan2(dy, dx) - yaw
            error = math.atan2(math.sin(error), math.cos(error))
            cmd.angular.z = 2.0 * error
            cmd.linear.x = min(0.8, distance) * max(0.0, math.cos(error))
        self.publisher.publish(cmd)


def main():
    rclpy.init()
    try:
        rclpy.spin(Follower())
    except KeyboardInterrupt:
        print("Follower stopped")
