#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np

class ColorDetectionNode(Node):
    def __init__(self):
        super().__init__('color_detection_node')
        
        # Create a subscriber for the camera image
        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10)
        
        # Create publishers for detected color masks
        self.red_pub = self.create_publisher(Image, '/detected/red', 10)
        self.green_pub = self.create_publisher(Image, '/detected/green', 10)
        self.blue_pub = self.create_publisher(Image, '/detected/blue', 10)
        
        self.bridge = CvBridge()
        
        # Define color ranges in HSV
        self.color_ranges = {
            'red': [(0, 100, 100), (10, 255, 255)],  # Red can also be 160-180
            'green': [(35, 100, 100), (85, 255, 255)],
            'blue': [(100, 100, 100), (130, 255, 255)]
        }
        
    def image_callback(self, msg):
        try:
            # Convert ROS Image message to OpenCV image
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            
            # Convert to HSV color space
            hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
            
            # Detect colors
            for color, (lower, upper) in self.color_ranges.items():
                # Create numpy arrays from the boundaries
                lower = np.array(lower)
                upper = np.array(upper)
                
                # Create a mask for the current color
                mask = cv2.inRange(hsv, lower, upper)
                
                # Apply the mask
                result = cv2.bitwise_and(cv_image, cv_image, mask=mask)
                
                # Convert the result back to a ROS message
                ros_result = self.bridge.cv2_to_imgmsg(result, encoding='bgr8')
                
                # Publish the result on the appropriate topic
                if color == 'red':
                    self.red_pub.publish(ros_result)
                elif color == 'green':
                    self.green_pub.publish(ros_result)
                elif color == 'blue':
                    self.blue_pub.publish(ros_result)
                
        except Exception as e:
            self.get_logger().error(f'Error processing image: {str(e)}')

def main(args=None):
    rclpy.init(args=args)
    color_detection_node = ColorDetectionNode()
    rclpy.spin(color_detection_node)
    color_detection_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()