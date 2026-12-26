import math

import rclpy
from geometry_msgs.msg import PoseStamped, Twist
from rclpy.duration import Duration
from rclpy.node import Node


class RobotSim(Node):
    def __init__(self):
        super().__init__("robot_sim")
        self.can_fly = self.declare_parameter("can_fly", False).value
        self.x = self.y = self.z = self.yaw = 0.0
        self.cmd = Twist() #velocity command
        self.create_subscription(Twist, "cmd_vel", self.on_command, 10)
        self.publisher = self.create_publisher(PoseStamped, "pose", 10)
        self.dt = 0.05
        self.time_last_command = self.get_clock().now()
        self.create_timer(self.dt, self.update)

    def on_command(self, msg):
        self.cmd = msg
        self.time_last_command = self.get_clock().now()

    def update(self):
        elapsed = self.get_clock().now() - self.time_last_command
        if elapsed > Duration(seconds=1) and self.cmd != Twist():
            self.get_logger().warn("No command for 1 second, stopping")
            self.cmd = Twist()
        v = self.cmd.linear
        self.yaw += self.cmd.angular.z * self.dt
        self.x += (v.x * math.cos(self.yaw) - v.y * math.sin(self.yaw)) * self.dt
        self.y += (v.x * math.sin(self.yaw) + v.y * math.cos(self.yaw)) * self.dt
        if self.can_fly:
            self.z = max(0.0, self.z + v.z * self.dt)

        msg = PoseStamped() #position and direction with a timestamp
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "world"
        msg.pose.position.x = self.x
        msg.pose.position.y = self.y
        msg.pose.position.z = self.z
        msg.pose.orientation.z = math.sin(self.yaw / 2)
        msg.pose.orientation.w = math.cos(self.yaw / 2)
        self.publisher.publish(msg)

def main():
    rclpy.init()
    try:
        rclpy.spin(RobotSim())
    except KeyboardInterrupt:
        print("Simulator stopped")
