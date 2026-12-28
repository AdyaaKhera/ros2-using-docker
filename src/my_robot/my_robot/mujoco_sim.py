from geometry_msgs.msg import PoseStamped, Twist
import mujoco.viewer
from my_robot.world import MODELS_LITE, World
import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray


class MujocoSim(Node):
    def __init__(self):
        super().__init__("mujoco_sim")
        self.world = World()
        # Keep the full model for physics and draw a low-poly copy.
        self.viewer_world = World(MODELS_LITE)
        self.viewer = mujoco.viewer.launch_passive(
            self.viewer_world.model, self.viewer_world.data
        )
        self.start = self.last_command = self.last_walk = self.get_clock().now()
        self.create_subscription(Twist, "/drone/cmd_vel", self.on_drone, 10)
        self.create_subscription(Twist, "/quadruped/cmd_vel", self.on_walk, 10)
        self.poses = {
            "drone/x2": self.create_publisher(PoseStamped, "/drone/pose", 10),
            "quadruped/base": self.create_publisher(PoseStamped, "/quadruped/pose", 10),
        }
        self.state = self.create_publisher(Float64MultiArray, "/sim_state", 1)
        self.create_timer(0.02, self.update)

    def on_drone(self, msg):
        self.last_command = self.get_clock().now()
        self.world.velocity[:] = [msg.linear.x, msg.linear.y,
                                  msg.linear.z, msg.angular.z]

    def on_walk(self, msg):
        self.last_walk = self.get_clock().now()
        self.world.walk_command[:] = [msg.linear.x, msg.linear.y, msg.angular.z]

    def update(self):
        if not self.viewer.is_running():
            rclpy.try_shutdown()
            return

        now = self.get_clock().now()
        elapsed = (now - self.start).nanoseconds / 1e9
        if now - self.last_command > Duration(seconds=1):
            self.world.velocity[:] = 0  # watchdog: hover in place
        if now - self.last_walk > Duration(seconds=1):
            self.world.walk_command[:] = 0
        for _ in range(100):  # catch up with real time, 0.2 s at most
            if self.world.data.time >= elapsed:
                break
            self.world.step()

        self.state.publish(Float64MultiArray(data=self.world.data.qpos.tolist()))
        for body, publisher in self.poses.items():
            state = self.world.data.body(body)
            msg = PoseStamped()
            msg.header.stamp = now.to_msg()
            msg.header.frame_id = "world"
            p, q = msg.pose.position, msg.pose.orientation
            p.x, p.y, p.z = map(float, state.xpos)
            q.w, q.x, q.y, q.z = map(float, state.xquat)
            publisher.publish(msg)
        self.viewer_world.data.qpos[:] = self.world.data.qpos
        self.viewer_world.data.time = self.world.data.time
        mujoco.mj_kinematics(
            self.viewer_world.model, self.viewer_world.data
        )
        self.viewer.sync()


def main():
    rclpy.init()
    node = MujocoSim()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Simulator stopped')
    finally:
        node.viewer.close()
        node.destroy_node()
        rclpy.try_shutdown()
