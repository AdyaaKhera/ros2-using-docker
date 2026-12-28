import array
import io
import os

from PIL import Image
import mujoco
from my_robot.world import MODELS_LITE, World
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CompressedImage
from std_msgs.msg import Float64MultiArray

WIDTH, HEIGHT = 640, 480
SMOOTH = 2  # draw this many times bigger, then shrink to smooth the edges
FPS = 20
JPEG_QUALITY = 85


class Camera(Node):
    def __init__(self):
        super().__init__("camera")
        self.world = World(MODELS_LITE)  # separate model, used only for drawing
        width, height = WIDTH * SMOOTH, HEIGHT * SMOOTH
        self.world.model.vis.global_.offwidth = width
        self.world.model.vis.global_.offheight = height
        # Draw in this thread only: helper threads cost more CPU than they save
        os.environ.setdefault("LP_NUM_THREADS", "0")
        self.renderer = mujoco.Renderer(self.world.model, height, width)
        self.renderer.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = False
        self.view = mujoco.MjvCamera()
        self.view.lookat[:] = [1.0, 1.0, 0.5]
        self.view.distance = 4.5
        self.view.azimuth = 120
        self.view.elevation = -20
        self.create_subscription(Float64MultiArray, "/sim_state", self.on_state, 1)
        self.publisher = self.create_publisher(
            CompressedImage, "/camera/compressed", 1)
        self.create_timer(1 / FPS, self.take_picture)

    def on_state(self, msg):
        self.world.data.qpos[:] = msg.data

    def take_picture(self):
        if self.publisher.get_subscription_count() == 0:
            return

        mujoco.mj_forward(self.world.model, self.world.data)
        self.renderer.update_scene(self.world.data, self.view)
        picture = Image.fromarray(self.renderer.render()).reduce(SMOOTH)
        jpeg = io.BytesIO()
        picture.save(jpeg, "JPEG", quality=JPEG_QUALITY)
        msg = CompressedImage()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "camera"
        msg.format = "jpeg"
        msg.data = array.array("B", jpeg.getvalue())
        self.publisher.publish(msg)


def main():
    rclpy.init()
    try:
        rclpy.spin(Camera())
    except KeyboardInterrupt:
        print("Camera stopped")
