import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class Ecouteur(Node):
    def __init__(self):
        super().__init__("ecouteur")
        self.create_subscription(String, "chatter", self.recevoir, 10)

    def recevoir(self, message_recu):
        self.get_logger().info(f"Reçu : {message_recu.data}")


def main():
    rclpy.init()
    try:
        rclpy.spin(Ecouteur())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # arrêt normal avec Ctrl+C
    rclpy.try_shutdown()
