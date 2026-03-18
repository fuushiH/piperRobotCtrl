#!/usr/bin/env python3
from piper_sdk import C_PiperInterface
import time
import math

# Piper机械臂关节角度限制（单位：度）
JOINT_LIMITS = {
    'j1': (-150.0, 150.0),
    'j2': (0.0, 180.0),
    'j3': (-170.0, 0.0),
    'j4': (-100.0, 100.0),
    'j5': (-70.0, 70.0),
    'j6': (-120.0, 120.0),
}

def check_joint_limits(joint_angles):
    valid = True
    warnings = []
    
    for joint_name, angle in joint_angles.items():
        if joint_name in JOINT_LIMITS:
            min_limit, max_limit = JOINT_LIMITS[joint_name]
            if angle < min_limit or angle > max_limit:
                valid = False
                warnings.append(f"⚠️  警告: {joint_name.upper()} 角度 {angle:.2f}° 超出限制 [{min_limit:.1f}°, {max_limit:.1f}°]")
    
    return valid, warnings

def control_piper_j1(target_j1_deg):
    joint_angles = {'j1': target_j1_deg}
    valid, warnings = check_joint_limits(joint_angles)
    
    if warnings:
        print('\n' + '='*50)
        print('⚠️  角度限制检查警告 ⚠️')
        print('='*50)
        for w in warnings:
            print(w)
        print('='*50)
    
    if not valid:
        print('\n❌ 命令已终止: 存在超限角度，未执行控制命令')
        print('请调整目标角度后重试')
        return False
    
    print(f'\n✅ 角度检查通过: J1={target_j1_deg:.2f}° 在有效范围内')
    
    piper = C_PiperInterface(can_name='can0')
    piper.ConnectPort()
    print('CAN端口已连接')
    
    time.sleep(0.5)
    
    print('正在使能机械臂...')
    enable_status = False
    for i in range(10):
        piper.EnableArm(7)
        piper.GripperCtrl(0, 1000, 0x01, 0)
        
        enable_status = (
            piper.GetArmLowSpdInfoMsgs().motor_1.foc_status.driver_enable_status and
            piper.GetArmLowSpdInfoMsgs().motor_2.foc_status.driver_enable_status and
            piper.GetArmLowSpdInfoMsgs().motor_3.foc_status.driver_enable_status and
            piper.GetArmLowSpdInfoMsgs().motor_4.foc_status.driver_enable_status and
            piper.GetArmLowSpdInfoMsgs().motor_5.foc_status.driver_enable_status and
            piper.GetArmLowSpdInfoMsgs().motor_6.foc_status.driver_enable_status
        )
        print(f'使能状态: {enable_status}')
        if enable_status:
            break
        time.sleep(0.5)
    
    if not enable_status:
        print('❌ 使能失败!')
        return False
    
    print('✅ 机械臂已使能')
    
    joint_msgs = piper.GetArmJointMsgs()
    print(f'\n当前关节角度:')
    print(f'  J1: {joint_msgs.joint_state.joint_1/1000:.2f}°')
    print(f'  J2: {joint_msgs.joint_state.joint_2/1000:.2f}°')
    print(f'  J3: {joint_msgs.joint_state.joint_3/1000:.2f}°')
    print(f'  J4: {joint_msgs.joint_state.joint_4/1000:.2f}°')
    print(f'  J5: {joint_msgs.joint_state.joint_5/1000:.2f}°')
    print(f'  J6: {joint_msgs.joint_state.joint_6/1000:.2f}°')
    
    piper.MotionCtrl_1(0x00, 0x00, 0x00)
    piper.MotionCtrl_2(0x01, 0x01, 30)
    
    # 目标角度 (SDK使用度数*1000，必须为整数)
    joint_1 = int(target_j1_deg * 1000)
    joint_2 = int(joint_msgs.joint_state.joint_2)
    joint_3 = int(joint_msgs.joint_state.joint_3)
    joint_4 = int(joint_msgs.joint_state.joint_4)
    joint_5 = int(joint_msgs.joint_state.joint_5)
    joint_6 = int(joint_msgs.joint_state.joint_6)
    
    print(f'\n正在控制J1旋转到 {target_j1_deg}°...')
    
    for i in range(100):
        piper.JointCtrl(joint_1, joint_2, joint_3, joint_4, joint_5, joint_6)
        time.sleep(0.02)
    
    time.sleep(1)
    
    joint_msgs = piper.GetArmJointMsgs()
    print(f'\n最终关节角度:')
    print(f'  J1: {joint_msgs.joint_state.joint_1/1000:.2f}°')
    
    print('\n✅ 控制完成!')
    return True


if __name__ == '__main__':
    import sys
    
    target_angle = 60.0
    
    if len(sys.argv) > 1:
        try:
            target_angle = float(sys.argv[1])
        except ValueError:
            print(f'❌ 无效的角度参数: {sys.argv[1]}')
            sys.exit(1)
    
    print(f'目标J1角度: {target_angle}°')
    control_piper_j1(target_angle)
