import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class Bavard(Node):
    def __init__(self):
        super().__init__("bavard")
        self.declare_parameter("texte", "Bonjour ROS 2")
        self.pub = self.create_publisher(String, "chatter", 10)
        self.create_timer(0.5, self.publier)

    def publier(self):
        mon_message = String()
        mon_message.data = self.get_parameter("texte").value
        self.pub.publish(mon_message)


def main():
    rclpy.init()
    try:
        rclpy.spin(Bavard())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # arrêt normal avec Ctrl+C
    rclpy.try_shutdown()
