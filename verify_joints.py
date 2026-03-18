#!/usr/bin/env python3
# -*-coding:utf8-*-
"""
Verify each joint movement sequentially
J1 +30°, J2 +20°, J3 -20°, J4 +20°, J5 +30°, J6 +60°
"""

import time
from piper_sdk import C_PiperInterface


def wait_motion_complete(piper, target, joint_idx, timeout=10):
    """Wait until motion is complete based on position convergence"""
    start = time.time()
    last_pos = None
    stable_count = 0
    
    while True:
        elapsed = time.time() - start
        
        j1 = piper.GetArmJointMsgs().joint_state.joint_1 / 1000.0
        j2 = piper.GetArmJointMsgs().joint_state.joint_2 / 1000.0
        j3 = piper.GetArmJointMsgs().joint_state.joint_3 / 1000.0
        j4 = piper.GetArmJointMsgs().joint_state.joint_4 / 1000.0
        j5 = piper.GetArmJointMsgs().joint_state.joint_5 / 1000.0
        j6 = piper.GetArmJointMsgs().joint_state.joint_6 / 1000.0
        positions = [j1, j2, j3, j4, j5, j6]
        
        current_pos = positions[joint_idx]
        error = abs(current_pos - target[joint_idx])
        
        if error < 0.5:
            stable_count += 1
            if stable_count >= 5:
                return True, positions
        else:
            stable_count = 0
        
        if elapsed > timeout:
            return False, positions
        
        time.sleep(0.05)


def enable_arm(piper):
    """Enable the arm"""
    print("Enabling arm...")
    piper.EnableArm(7)
    piper.GripperCtrl(0, 1000, 0x01, 0)
    
    timeout = 5
    start_time = time.time()
    
    while True:
        elapsed = time.time() - start_time
        enable_flag = (
            piper.GetArmLowSpdInfoMsgs().motor_1.foc_status.driver_enable_status
            and piper.GetArmLowSpdInfoMsgs().motor_2.foc_status.driver_enable_status
            and piper.GetArmLowSpdInfoMsgs().motor_3.foc_status.driver_enable_status
            and piper.GetArmLowSpdInfoMsgs().motor_4.foc_status.driver_enable_status
            and piper.GetArmLowSpdInfoMsgs().motor_5.foc_status.driver_enable_status
            and piper.GetArmLowSpdInfoMsgs().motor_6.foc_status.driver_enable_status
        )
        
        if enable_flag:
            print("Arm enabled!")
            return True
        
        if elapsed > timeout:
            print("Enable timeout!")
            return False
        
        time.sleep(0.3)


def move_joint(piper, joint_idx, delta_deg, current_positions):
    """Move a single joint by delta degrees"""
    target = current_positions.copy()
    target[joint_idx] += delta_deg
    
    print(f"\n>>> Moving J{joint_idx + 1} by {delta_deg:+.1f}°")
    print(f"    Target: J{joint_idx + 1} = {target[joint_idx]:.2f}°")
    
    piper.MotionCtrl_1(0x00, 0x00, 0x00)
    piper.MotionCtrl_2(0x01, 0x01, 30)
    
    j_raw = [int(p * 1000) for p in target]
    piper.JointCtrl(j_raw[0], j_raw[1], j_raw[2], j_raw[3], j_raw[4], j_raw[5])
    
    success, positions = wait_motion_complete(piper, target, joint_idx)
    
    print(f"    Result: J1={positions[0]:.2f}°, J2={positions[1]:.2f}°, J3={positions[2]:.2f}°, "
          f"J4={positions[3]:.2f}°, J5={positions[4]:.2f}°, J6={positions[5]:.2f}°")
    
    return positions


def main():
    can_port = "can0"
    
    piper = C_PiperInterface(can_name=can_port)
    piper.ConnectPort()
    
    print("Connecting to Piper arm...")
    time.sleep(0.5)
    
    if not enable_arm(piper):
        return
    
    print("\n" + "="*60)
    print("Starting joint verification sequence")
    print("="*60)
    
    print("\n[Step 0] Reading current position...")
    positions = [
        piper.GetArmJointMsgs().joint_state.joint_1 / 1000.0,
        piper.GetArmJointMsgs().joint_state.joint_2 / 1000.0,
        piper.GetArmJointMsgs().joint_state.joint_3 / 1000.0,
        piper.GetArmJointMsgs().joint_state.joint_4 / 1000.0,
        piper.GetArmJointMsgs().joint_state.joint_5 / 1000.0,
        piper.GetArmJointMsgs().joint_state.joint_6 / 1000.0,
    ]
    print(f"Current: J1={positions[0]:.2f}°, J2={positions[1]:.2f}°, J3={positions[2]:.2f}°, "
          f"J4={positions[3]:.2f}°, J5={positions[4]:.2f}°, J6={positions[5]:.2f}°")
    
    movements = [
        (0, +30, "J1"),
        (1, +20, "J2"),
        (2, -20, "J3"),
        (3, +20, "J4"),
        (4, +30, "J5"),
        (5, +60, "J6"),
    ]
    
    for joint_idx, delta, name in movements:
        positions = move_joint(piper, joint_idx, delta, positions)
        time.sleep(0.5)
    
    print("\n" + "="*60)
    print("All joint movements completed!")
    print(f"Final: J1={positions[0]:.2f}°, J2={positions[1]:.2f}°, J3={positions[2]:.2f}°, "
          f"J4={positions[3]:.2f}°, J5={positions[4]:.2f}°, J6={positions[5]:.2f}°")
    print("="*60)


if __name__ == "__main__":
    main()
