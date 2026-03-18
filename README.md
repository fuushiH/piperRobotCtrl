# Piper机械臂 ROS2 Foxy 工作空间

## 环境信息
- Ubuntu: 20.04 LTS
- ROS2: Foxy Fitzroy
- SDK: piper_sdk

## 使用步骤

### 1. 激活CAN模块
bash find_all_can_port.sh
bash can_activate.sh can0 1000000

### 2. 启动控制节点
source /opt/ros/foxy/setup.bash
source install/setup.bash
ros2 run piper piper_ctrl_single_node

### 3. 使能机械臂
ros2 service call /enable_srv std_srvs/srv/SetBool "{enable_request: true}"

### 4. 控制关节
ros2 topic pub /joint_states sensor_msgs/msg/JointState "{name: [joint1,joint2,joint3,joint4,joint5,joint6,joint7], position: [0.2,0.2,-0.2,0.3,-0.2,0.5,0.01]}"

## 主要话题
- /joint_states - 关节控制
- /arm_status - 机械臂状态
- /end_pose - 末端位姿

## 主要服务
- /enable_srv - 使能/失能
- /stop_srv - 停止
- /reset_srv - 重置
- /go_zero_srv - 归零

