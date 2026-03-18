# AGENTS.md - Piper ROS2 Workspace

Guidance for agentic coding agents working in this ROS2 Foxy workspace for the Piper robotic arm.

## Project Overview

ROS2 Foxy workspace for controlling the Piper robotic arm via CAN interface.

**Packages:**
- **piper** - Main Python control node (`src/piper_ros/src/piper/`)
- **piper_msgs** - Custom ROS2 messages and services
- **piper_description** - URDF descriptions, meshes, and launch files

## Environment Setup

```bash
source /opt/ros/foxy/setup.bash
cd /root/piper_ros2_ws
source install/setup.bash
```

## Build Commands

```bash
colcon build                                    # Build all packages
colcon build --packages-select piper            # Build specific package
colcon build --symlink-install                  # Build with symlink for development
rm -rf build/ install/ log/ && colcon build     # Clean build
```

## Test Commands

```bash
colcon test --packages-select piper                                         # Run all tests
cd src/piper_ros/src/piper && python3 -m pytest test/test_flake8.py -v     # Single test file
python3 -m pytest test/test_flake8.py::test_flake8 -v                       # Specific test
colcon test --packages-select piper --event-handlers console_direct+         # Verbose
```

## Lint Commands

```bash
ament_flake8 src/piper_ros/src/piper/           # PEP8 style check
ament_pep257 src/piper_ros/src/piper/           # Docstring check
ament_copyright src/piper_ros/src/piper/        # Copyright check
colcon test --packages-select piper             # Run all linters
```

## Code Style Guidelines

### Python Style

#### Imports (order: standard library, third-party, local packages)

```python
# Standard library
import time
import threading
import argparse
import math

# Third-party
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Bool
from piper_sdk import C_PiperInterface
from scipy.spatial.transform import Rotation as R
from numpy import clip

# Local packages
from piper_msgs.msg import PiperStatusMsg, PosCmd
from piper_msgs.srv import Enable
from geometry_msgs.msg import Pose
```

#### File Header

```python
#!/usr/bin/env python3
# -*-coding:utf8-*-
```

#### Naming Conventions

- **Classes**: PascalCase (`PiperRosNode`)
- **Functions/Methods**: snake_case (`publish_thread`, `pos_callback`)
- **Private members**: Double underscore prefix (`__enable_flag`)
- **Constants**: UPPER_SNAKE_CASE (`TIMEOUT_DURATION`)
- **ROS node names**: snake_case (`piper_ctrl_single_node`)

#### Type Hints

```python
def __init__(self) -> None:
    ...

def GetEnableFlag(self) -> bool:
    ...

def pos_callback(self, pos_data: PosCmd) -> None:
    ...

joint_0: float = (self.piper.GetArmJointMsgs().joint_state.joint_1 / 1000) * 0.017444
```

#### Docstrings

```python
def pos_callback(self, pos_data):
    """Callback function for subscribing to the end effector pose

    Args:
        pos_data (PosCmd): The position data
    """
    ...
```

#### Logging

```python
self.get_logger().info(f"can_port is {self.can_port}")
self.get_logger().info(f"Received PosCmd: x={pos_data.x}")
```

#### Error Handling

```python
def main(args=None):
    rclpy.init(args=args)
    node = PiperRosNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
```

### ROS2 Node Structure

```python
class PiperRosNode(Node):
    def __init__(self) -> None:
        super().__init__('node_name')
        self.declare_parameter('param_name', default_value)
        self.param = self.get_parameter('param_name').get_parameter_value().type_value
        self.pub = self.create_publisher(MsgType, 'topic_name', 10)
        self.create_subscription(MsgType, 'topic_name', self.callback, 10)
        self.srv = self.create_service(SrvType, 'service_name', self.handle_service)
```

### Launch Files

```python
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    param_arg = DeclareLaunchArgument('param_name', default_value='default',
                                       description='Parameter description')
    node = Node(
        package='package_name',
        executable='executable_name',
        parameters=[{'param_name': LaunchConfiguration('param_name')}]
    )
    return LaunchDescription([param_arg, node])
```

### CMake/ament_cmake Style

```cmake
cmake_minimum_required(VERSION 3.8)
project(package_name)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
```

### Message/Service Definitions

```text
# PosCmd.msg
float64 x
float64 y
float64 z
float64 roll
float64 pitch
float64 yaw
float64 gripper
int32 mode1
int32 mode2

# Enable.srv
bool enable_request
---
bool enable_response
```

## Running the System

```bash
bash can_activate.sh can0 1000000                                                  # Activate CAN
ros2 run piper piper_single_ctrl --ros-args -p can_port:=can0                     # Run node
ros2 launch piper start_single_piper.launch.py can_port:=can0 auto_enable:=false # Launch
ros2 service call /enable_srv piper_msgs/srv/Enable "{enable_request: true}"      # Enable
```

## Key Topics and Services

| Name | Type | Description |
|------|------|-------------|
| `/joint_states` | sensor_msgs/JointState | Joint control (subscribe) |
| `/joint_states_single` | sensor_msgs/JointState | Joint feedback (publish) |
| `/arm_status` | PiperStatusMsg | Arm status (publish) |
| `/end_pose` | geometry_msgs/Pose | End effector pose (publish) |
| `/pos_cmd` | PosCmd | End effector control (subscribe) |
| `/enable_srv` | Enable | Enable/disable arm (service) |

## Dependencies

```bash
pip3 install piper_sdk python-can scipy
sudo apt install ros-$ROS_DISTRO-ros2-control ros-$ROS_DISTRO-ros2-controllers \
                 ros-$ROS_DISTRO-controller-manager ros-$ROS_DISTRO-joint-state-publisher-gui \
                 ros-$ROS_DISTRO-robot-state-publisher ros-foxy-xacro
```

## Notes

- Always source ROS2 and workspace before building/running
- CAN interface must be activated before starting the control node
- Use `--symlink-install` for development to avoid rebuilding after Python changes
- Robot arm uses joint angles in radians; internal conversion handles degrees
