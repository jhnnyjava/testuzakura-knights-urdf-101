from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, TimerAction, ExecuteProcess
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration
import os
import xacro
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    share_dir = get_package_share_directory('new_robot_urdf_description')

    xacro_file = os.path.join(share_dir, 'urdf', 'new_robot_urdf.xacro')
    robot_description_config = xacro.process_file(xacro_file)
    robot_urdf = robot_description_config.toxml()

    # Launch arguments
    robot_name_arg = DeclareLaunchArgument('robot_name', default_value='new_robot_urdf', description='Name for the spawned entity')
    spawn_delay_arg = DeclareLaunchArgument('spawn_delay', default_value='2.0', description='Delay (seconds) before spawning the robot')

    robot_name = LaunchConfiguration('robot_name')
    spawn_delay = LaunchConfiguration('spawn_delay')

    # Do not set explicit node names to avoid collisions when running multiple launches
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[
            {'robot_description': robot_urdf}
        ]
    )

    # Make joint_state_publisher optional so display.launch.py can own it
    publish_joint_state_arg = DeclareLaunchArgument('publish_joint_state', default_value='False', description='If true start joint_state_publisher from gazebo launch')
    publish_joint_state = LaunchConfiguration('publish_joint_state')

    joint_state_publisher_node = Node(
        condition=IfCondition(publish_joint_state),
        package='joint_state_publisher',
        executable='joint_state_publisher',
    )

    gazebo_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('gazebo_ros'),
                'launch',
                'gzserver.launch.py'
            ])
        ]),
        launch_arguments={
            'pause': 'true'
        }.items()
    )

    gazebo_client = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('gazebo_ros'),
                'launch',
                'gzclient.launch.py'
            ])
        ])
    )

    # Spawn node using the robot_description topic (robot_description is published by robot_state_publisher)
    urdf_spawn_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-entity', robot_name,
            '-topic', 'robot_description',
            '-z', '0.01'
        ],
        output='screen'
    )

    # Try deleting an existing entity with the same name before spawning to avoid duplicates.
    # This uses a fixed default name (matches default of robot_name_arg). If you change robot_name at runtime,
    # call the delete service manually or set up a small Python node to call it dynamically.
    delete_existing = ExecuteProcess(
        cmd=['ros2', 'service', 'call', '/delete_entity', 'gazebo_msgs/srv/DeleteEntity', "{name: 'new_robot_urdf'}"],
        output='screen'
    )

    # Delay spawn so Gazebo and the robot_state_publisher topic are ready
    delayed_delete = TimerAction(period=0.5, actions=[delete_existing])
    delayed_spawn = TimerAction(period=spawn_delay, actions=[urdf_spawn_node])

    return LaunchDescription([
        robot_name_arg,
        spawn_delay_arg,
        publish_joint_state_arg,
        robot_state_publisher_node,
        joint_state_publisher_node,
        gazebo_server,
        gazebo_client,
        delayed_delete,
        delayed_spawn,
    ])
