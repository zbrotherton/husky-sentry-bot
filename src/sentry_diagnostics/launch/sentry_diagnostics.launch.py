from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare('sentry_diagnostics')
    config = LaunchConfiguration('monitor_config')
    diagnostics_topic = LaunchConfiguration('diagnostics_topic')
    common = 'diagnostic_common_diagnostics'

    def monitor(executable, name, overrides=None, **kwargs):
        return Node(
            package=common,
            executable=executable,
            name=name,
            namespace='/',
            parameters=[config] + ([overrides] if overrides else []),
            remappings=[('/diagnostics', diagnostics_topic)],
            output='screen',
            **kwargs,
        )

    return LaunchDescription([
        DeclareLaunchArgument('monitor_config', default_value=PathJoinSubstitution([
            share, 'config', 'monitors.yaml'])),
        DeclareLaunchArgument('analyzer_config', default_value=PathJoinSubstitution([
            share, 'config', 'analyzers.yaml'])),
        DeclareLaunchArgument('diagnostics_topic', default_value='/diagnostics'),
        DeclareLaunchArgument('aggregator_service',
            default_value='/diagnostic_aggregator/set_parameters_atomically'),
        DeclareLaunchArgument('register_analyzers', default_value='true'),
        DeclareLaunchArgument('disk_path', default_value='~',
            description='Existing path on the filesystem used for bag recordings'),
        DeclareLaunchArgument('enable_ntp', default_value='true'),
        DeclareLaunchArgument('ntp_hostname', default_value='0.pool.ntp.org',
            description='Reachable NTP reference; override for field deployments'),
        DeclareLaunchArgument('ntp_port', default_value='123'),
        DeclareLaunchArgument('ntp_warn_us', default_value='5000'),
        DeclareLaunchArgument('ntp_error_us', default_value='50000'),

        monitor('cpu_monitor.py', 'jetson_cpu'),
        monitor('ram_monitor.py', 'jetson_ram'),
        monitor('hd_monitor.py', 'jetson_disk', {
            'path': ParameterValue(LaunchConfiguration('disk_path'), value_type=str),
        }),
        monitor('sensors_monitor.py', 'jetson_sensors'),
        # Unlike the other monitors, Jazzy's NTP server and thresholds are
        # command-line arguments, not ROS parameters. Only frequency is a ROS parameter.
        monitor('ntp_monitor.py', 'jetson_ntp',
            condition=IfCondition(LaunchConfiguration('enable_ntp')),
            arguments=[
                '--ntp_hostname', LaunchConfiguration('ntp_hostname'),
                '--ntp_port', LaunchConfiguration('ntp_port'),
                '--offset-tolerance', LaunchConfiguration('ntp_warn_us'),
                '--error-offset-tolerance', LaunchConfiguration('ntp_error_us'),
                '--diag-hostname', 'sentry_jetson',
                '--no-self-test',
            ]),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(PathJoinSubstitution([
                share, 'launch', 'register_analyzers.launch.py'])),
            condition=IfCondition(LaunchConfiguration('register_analyzers')),
            launch_arguments={
                'analyzer_config': LaunchConfiguration('analyzer_config'),
                'aggregator_service': LaunchConfiguration('aggregator_service'),
            }.items(),
        ),
    ])
