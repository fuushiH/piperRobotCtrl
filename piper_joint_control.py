#!/usr/bin/env python3
# -*-coding:utf8-*-
"""
Piper机械臂关节控制脚本
支持自定义目标角度、角度极限警告、干涉警告

使用方法：
1. 修改 TARGET_JOINTS 中的目标角度
2. 运行: python3 piper_joint_control.py
"""

import time
from piper_sdk import C_PiperInterface

# ============================================================
# 用户配置区域 - 在这里修改目标角度
# ============================================================

# 目标关节角度（单位：度）
# 设为 None 表示保持当前位置不变
TARGET_JOINTS = {
    "J1": +30.0,    # 关节1：-160° ~ +160°
    "J2": +45.0,    # 关节2：0° ~ +180°
    "J3": -30.0,    # 关节3：-170° ~ +170°
    "J4": +20.0,    # 关节4：-100° ~ +100°
    "J5": +30.0,    # 关节5：-70° ~ +70°
    "J6": +45.0,    # 关节6：-120° ~ +120°
}

# 运动速度（0-100）
MOTION_SPEED = 30

# ============================================================
# 关节限制配置（单位：度）
# 基于SDK返回的关节限制参数
# ============================================================

JOINT_LIMITS = {
    "J1": {"min": -160.0, "max": +160.0},
    "J2": {"min": 0.0,    "max": +180.0},
    "J3": {"min": -170.0, "max": +170.0},
    "J4": {"min": -100.0, "max": +100.0},
    "J5": {"min": -70.0,  "max": +70.0},
    "J6": {"min": -120.0, "max": +120.0},
}

# ============================================================
# 干涉检测配置
# 基于运动学分析，Piper机械臂的主要干涉风险：
# - 连杆长度：大臂L2=285mm, 小臂L3=251mm
# - J2范围：0° ~ 180°（0°水平向前，180°垂直向上）
# - 当J2和J3处于特定角度组合时可能发生碰撞
# ============================================================

INTERFERENCE_RULES = [
    {
        "name": "大臂小臂向前折叠碰撞",
        "condition": lambda j: j["J2"] < 20 and j["J3"] > 90,
        "warning": "J2 < 20° 且 J3 > 90°，大臂水平时小臂过度向上折叠，可能碰撞！"
    },
    {
        "name": "大臂小臂向后折叠碰撞",
        "condition": lambda j: j["J2"] > 160 and j["J3"] < -90,
        "warning": "J2 > 160° 且 J3 < -90°，大臂垂直时小臂过度向下折叠，可能碰撞！"
    },
    {
        "name": "末端过低风险",
        "condition": lambda j: j["J2"] < 15 and abs(j["J3"]) < 30,
        "warning": "J2 < 15° 且 J3接近伸直，末端可能低于工作台！"
    },
    {
        "name": "极限位置警告",
        "condition": lambda j: (j["J2"] > 170 or j["J2"] < 10) and abs(j["J3"]) > 150,
        "warning": "J2接近极限且J3大幅弯曲，机械臂处于极端姿态！"
    },
]


class PiperController:
    """Piper机械臂控制器"""
    
    def __init__(self, can_port="can0"):
        self.can_port = can_port
        self.piper = None
        self.current_positions = {"J1": 0, "J2": 0, "J3": 0, "J4": 0, "J5": 0, "J6": 0}
    
    def connect(self):
        """连接机械臂"""
        print(f"连接CAN接口: {self.can_port}")
        self.piper = C_PiperInterface(can_name=self.can_port)
        self.piper.ConnectPort()
        time.sleep(0.5)
        print("连接成功！")
    
    def enable(self):
        """使能机械臂"""
        print("正在使能机械臂...")
        self.piper.EnableArm(7)
        self.piper.GripperCtrl(0, 1000, 0x01, 0)
        
        timeout = 5
        start_time = time.time()
        
        while True:
            elapsed = time.time() - start_time
            enable_flag = (
                self.piper.GetArmLowSpdInfoMsgs().motor_1.foc_status.driver_enable_status
                and self.piper.GetArmLowSpdInfoMsgs().motor_2.foc_status.driver_enable_status
                and self.piper.GetArmLowSpdInfoMsgs().motor_3.foc_status.driver_enable_status
                and self.piper.GetArmLowSpdInfoMsgs().motor_4.foc_status.driver_enable_status
                and self.piper.GetArmLowSpdInfoMsgs().motor_5.foc_status.driver_enable_status
                and self.piper.GetArmLowSpdInfoMsgs().motor_6.foc_status.driver_enable_status
            )
            
            if enable_flag:
                print("使能成功！")
                return True
            
            if elapsed > timeout:
                print("使能超时！")
                return False
            
            time.sleep(0.3)
    
    def read_positions(self):
        """读取当前关节角度"""
        self.current_positions = {
            "J1": self.piper.GetArmJointMsgs().joint_state.joint_1 / 1000.0,
            "J2": self.piper.GetArmJointMsgs().joint_state.joint_2 / 1000.0,
            "J3": self.piper.GetArmJointMsgs().joint_state.joint_3 / 1000.0,
            "J4": self.piper.GetArmJointMsgs().joint_state.joint_4 / 1000.0,
            "J5": self.piper.GetArmJointMsgs().joint_state.joint_5 / 1000.0,
            "J6": self.piper.GetArmJointMsgs().joint_state.joint_6 / 1000.0,
        }
        return self.current_positions
    
    def check_joint_limits(self, target):
        """检查关节角度极限"""
        warnings = []
        errors = []
        
        for joint, angle in target.items():
            if angle is None:
                continue
            
            limits = JOINT_LIMITS[joint]
            
            if angle < limits["min"]:
                errors.append(f"❌ {joint}: {angle:.1f}° 超出下限 {limits['min']}°")
            elif angle > limits["max"]:
                errors.append(f"❌ {joint}: {angle:.1f}° 超出上限 {limits['max']}°")
            elif abs(angle - limits["min"]) < 10 or abs(angle - limits["max"]) < 10:
                warnings.append(f"⚠️  {joint}: {angle:.1f}° 接近极限位置")
        
        return errors, warnings
    
    def check_interference(self, target):
        """检查干涉风险"""
        warnings = []
        
        actual_target = self.current_positions.copy()
        for joint, angle in target.items():
            if angle is not None:
                actual_target[joint] = angle
        
        for rule in INTERFERENCE_RULES:
            if rule["condition"](actual_target):
                warnings.append(f"⚠️  [{rule['name']}] {rule['warning']}")
        
        return warnings
    
    def validate_target(self, target):
        """验证目标角度"""
        print("\n" + "="*60)
        print("目标角度验证")
        print("="*60)
        
        print("\n目标角度:")
        for joint, angle in target.items():
            if angle is not None:
                limits = JOINT_LIMITS[joint]
                print(f"  {joint}: {angle:+.1f}° (范围: {limits['min']}° ~ {limits['max']}°)")
            else:
                print(f"  {joint}: 保持当前位置")
        
        limit_errors, limit_warnings = self.check_joint_limits(target)
        interference_warnings = self.check_interference(target)
        
        if limit_errors:
            print("\n❌ 角度超限错误:")
            for err in limit_errors:
                print(f"  {err}")
        
        if limit_warnings:
            print("\n⚠️  角度警告:")
            for warn in limit_warnings:
                print(f"  {warn}")
        
        if interference_warnings:
            print("\n⚠️  干涉警告:")
            for warn in interference_warnings:
                print(f"  {warn}")
        
        if limit_errors:
            print("\n❌ 存在角度超限错误，无法执行运动！")
            return False
        
        if limit_warnings or interference_warnings:
            print("\n存在警告，是否继续？(y/n): ", end="")
            choice = input().strip().lower()
            if choice != 'y':
                print("已取消运动。")
                return False
        
        print("\n✅ 验证通过，准备执行运动。")
        return True
    
    def move_to(self, target, speed=30):
        """移动到目标位置"""
        self.read_positions()
        
        actual_target = self.current_positions.copy()
        for joint, angle in target.items():
            if angle is not None:
                actual_target[joint] = angle
        
        print("\n" + "="*60)
        print("开始运动")
        print("="*60)
        
        print(f"\n当前位置: J1={self.current_positions['J1']:.2f}°, "
              f"J2={self.current_positions['J2']:.2f}°, "
              f"J3={self.current_positions['J3']:.2f}°, "
              f"J4={self.current_positions['J4']:.2f}°, "
              f"J5={self.current_positions['J5']:.2f}°, "
              f"J6={self.current_positions['J6']:.2f}°")
        
        print(f"目标位置: J1={actual_target['J1']:.2f}°, "
              f"J2={actual_target['J2']:.2f}°, "
              f"J3={actual_target['J3']:.2f}°, "
              f"J4={actual_target['J4']:.2f}°, "
              f"J5={actual_target['J5']:.2f}°, "
              f"J6={actual_target['J6']:.2f}°")
        
        j_raw = [int(actual_target[f"J{i}"] * 1000) for i in range(1, 7)]
        
        self.piper.MotionCtrl_1(0x00, 0x00, 0x00)
        self.piper.MotionCtrl_2(0x01, 0x01, speed)
        self.piper.JointCtrl(j_raw[0], j_raw[1], j_raw[2], j_raw[3], j_raw[4], j_raw[5])
        
        print("\n运动中...")
        start = time.time()
        timeout = 15
        
        while True:
            elapsed = time.time() - start
            current = self.read_positions()
            
            errors = []
            for joint in ["J1", "J2", "J3", "J4", "J5", "J6"]:
                error = abs(current[joint] - actual_target[joint])
                errors.append(error)
            
            max_error = max(errors)
            
            if max_error < 0.5:
                print(f"\n✅ 运动完成！")
                self.print_positions()
                return True
            
            if elapsed > timeout:
                print(f"\n⚠️  运动超时，当前误差: {max_error:.2f}°")
                self.print_positions()
                return False
            
            print(f"\r  J1={current['J1']:.1f}° J2={current['J2']:.1f}° "
                  f"J3={current['J3']:.1f}° J4={current['J4']:.1f}° "
                  f"J5={current['J5']:.1f}° J6={current['J6']:.1f}° "
                  f"误差:{max_error:.1f}°", end="")
            time.sleep(0.1)
    
    def print_positions(self):
        """打印当前位置"""
        pos = self.read_positions()
        print(f"\n当前位置: J1={pos['J1']:.2f}°, "
              f"J2={pos['J2']:.2f}°, "
              f"J3={pos['J3']:.2f}°, "
              f"J4={pos['J4']:.2f}°, "
              f"J5={pos['J5']:.2f}°, "
              f"J6={pos['J6']:.2f}°")
    
    def go_home(self):
        """归零"""
        print("\n归零中...")
        home_target = {"J1": 0, "J2": 0, "J3": 0, "J4": 0, "J5": 0, "J6": 0}
        return self.move_to(home_target, speed=30)


def main():
    print("="*60)
    print("Piper机械臂关节控制")
    print("="*60)
    
    controller = PiperController(can_port="can0")
    
    controller.connect()
    
    if not controller.enable():
        print("使能失败，退出程序")
        return
    
    controller.read_positions()
    controller.print_positions()
    
    if not controller.validate_target(TARGET_JOINTS):
        return
    
    controller.move_to(TARGET_JOINTS, speed=MOTION_SPEED)
    
    print("\n" + "="*60)
    print("运动完成！")
    print("="*60)


if __name__ == "__main__":
    main()
