#!/bin/bash
# Piper机械臂ROS2启动脚本

# Source ROS2环境
source /opt/ros/foxy/setup.bash
# Source工作空间
source ~/piper_ros2_ws/install/setup.bash

# 启动piper控制节点
ros2 run piper piper_ctrl_single_node
