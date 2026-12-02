from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('analyzer_config', default_value=PathJoinSubstitution([
            FindPackageShare('sentry_diagnostics'), 'config', 'analyzers.yaml'])),
        DeclareLaunchArgument('aggregator_service',
            default_value='/diagnostic_aggregator/set_parameters_atomically'),
        Node(
            package='diagnostic_aggregator',
            executable='add_analyzer',
            name='sentry_add_analyzer',
            namespace='/',
            parameters=[LaunchConfiguration('analyzer_config')],
            remappings=[('/analyzers/set_parameters_atomically',
                         LaunchConfiguration('aggregator_service'))],
            output='screen',
        ),
    ])

