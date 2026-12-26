import array

import mujoco
import rclpy
from my_robot.world import World
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float64MultiArray


class Camera(Node):
    def __init__(self):
        super().__init__("camera")
        self.world = World()  # our own copy, used only for drawing
        self.renderer = mujoco.Renderer(self.world.model, 240, 320)
        self.renderer.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = False
        self.view = mujoco.MjvCamera()
        self.view.lookat[:] = [1.0, 1.0, 0.5]
        self.view.distance = 4.5
        self.view.azimuth = 120
        self.view.elevation = -20
        self.create_subscription(Float64MultiArray, "/sim_state", self.on_state, 1)
        self.publisher = self.create_publisher(Image, "/camera", 1)
        self.create_timer(0.1, self.take_picture)

    def on_state(self, msg):
        self.world.data.qpos[:] = msg.data

    def take_picture(self):
        mujoco.mj_forward(self.world.model, self.world.data)
        self.renderer.update_scene(self.world.data, self.view)
        frame = self.renderer.render()
        msg = Image()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "camera"
        msg.height, msg.width, _ = frame.shape
        msg.encoding = "rgb8"
        msg.step = msg.width * 3
        msg.data = array.array("B", frame.tobytes())
        self.publisher.publish(msg)


def main():
    rclpy.init()
    try:
        rclpy.spin(Camera())
    except KeyboardInterrupt:
        print("Camera stopped")
