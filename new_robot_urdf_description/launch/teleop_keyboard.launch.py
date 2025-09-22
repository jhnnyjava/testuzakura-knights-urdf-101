from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='teleop_twist_keyboard',
            executable='teleop_twist_keyboard',
            name='teleop_keyboard',
            prefix='xterm -e',
            output='screen',
            remappings=[
                ('/cmd_vel', '/robot/cmd_vel'),  # Adjust the topic name if needed
            ]
        )
    ])