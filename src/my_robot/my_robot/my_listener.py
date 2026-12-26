import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class MyListener(Node):
    def __init__(self):
        super().__init__("my_listener")
        self.count = 0
        self.subscription = self.create_subscription(
            String, "/chatter", self.on_message, 10
        )

    def on_message(self, msg):
        self.count += 1
        self.get_logger().info(f"I got {self.count} so far: {msg.data}")


def main():
    rclpy.init()
    try:
        rclpy.spin(MyListener())
    except KeyboardInterrupt:
        print("Listener stopped")
