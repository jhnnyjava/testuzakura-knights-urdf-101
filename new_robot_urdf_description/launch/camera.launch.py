from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='v4l2_camera',
            executable='v4l2_camera_node',
            name='pi_camera',
            parameters=[{
                'video_device': '/dev/video0',
                'pixel_format': 'YUYV',
                'image_size': [640, 480],
                'frame_rate': 30.0,
            }],
            remappings=[
                ('image_raw', '/camera/image_raw'),
            ]
        )
    ])