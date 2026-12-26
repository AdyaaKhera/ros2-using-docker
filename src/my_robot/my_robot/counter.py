import rclpy #this is the ros 2 library for pythong
from rclpy.node import Node
from std_msgs.msg import String


class Counter(Node):
    def __init__(self):
        super().__init__("counter") #this names the node counter
        self.count = 0
        self.publisher = self.create_publisher(String, "/chatter", 10) #this creates a publisher on the /chatter topic
        self.timer = self.create_timer(1.0, self.tick) #this sets up a timer to call the tick function every second

    def tick(self):
        self.count += 1
        msg = String()
        msg.data = f"My count is {self.count}"
        self.publisher.publish(msg)
        self.get_logger().info(msg.data)


def main():
    rclpy.init()
    try:
        rclpy.spin(Counter())
    except KeyboardInterrupt:
        print("Counter stopped")
