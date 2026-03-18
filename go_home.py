#!/usr/bin/env python3
# -*-coding:utf8-*-
"""
Move all joints to zero position (home position)
"""

import time
from piper_sdk import C_PiperInterface


def main():
    can_port = "can0"
    
    piper = C_PiperInterface(can_name=can_port)
    piper.ConnectPort()
    
    print("Connecting to Piper arm...")
    time.sleep(0.5)
    
    print("Enabling arm...")
    piper.EnableArm(7)
    piper.GripperCtrl(0, 1000, 0x01, 0)
    
    enable_flag = False
    timeout = 5
    start_time = time.time()
    
    while not enable_flag:
        elapsed_time = time.time() - start_time
        enable_flag = (
            piper.GetArmLowSpdInfoMsgs().motor_1.foc_status.driver_enable_status
            and piper.GetArmLowSpdInfoMsgs().motor_2.foc_status.driver_enable_status
            and piper.GetArmLowSpdInfoMsgs().motor_3.foc_status.driver_enable_status
            and piper.GetArmLowSpdInfoMsgs().motor_4.foc_status.driver_enable_status
            and piper.GetArmLowSpdInfoMsgs().motor_5.foc_status.driver_enable_status
            and piper.GetArmLowSpdInfoMsgs().motor_6.foc_status.driver_enable_status
        )
        print(f"Enable status: {enable_flag}")
        
        if enable_flag:
            print("Arm enabled successfully!")
            break
        
        if elapsed_time > timeout:
            print("Enable timeout!")
            return
        
        time.sleep(0.5)
    
    print("\nCurrent joint positions:")
    j1 = piper.GetArmJointMsgs().joint_state.joint_1 / 1000.0
    j2 = piper.GetArmJointMsgs().joint_state.joint_2 / 1000.0
    j3 = piper.GetArmJointMsgs().joint_state.joint_3 / 1000.0
    j4 = piper.GetArmJointMsgs().joint_state.joint_4 / 1000.0
    j5 = piper.GetArmJointMsgs().joint_state.joint_5 / 1000.0
    j6 = piper.GetArmJointMsgs().joint_state.joint_6 / 1000.0
    print(f"J1: {j1:.2f}°, J2: {j2:.2f}°, J3: {j3:.2f}°, J4: {j4:.2f}°, J5: {j5:.2f}°, J6: {j6:.2f}°")
    
    print("\nMoving to zero position...")
    piper.MotionCtrl_1(0x00, 0x00, 0x00)
    piper.MotionCtrl_2(0x01, 0x01, 30)
    
    piper.JointCtrl(0, 0, 0, 0, 0, 0)
    
    motion_timeout = 15
    motion_start = time.time()
    
    while True:
        elapsed = time.time() - motion_start
        
        j1 = piper.GetArmJointMsgs().joint_state.joint_1 / 1000.0
        j2 = piper.GetArmJointMsgs().joint_state.joint_2 / 1000.0
        j3 = piper.GetArmJointMsgs().joint_state.joint_3 / 1000.0
        j4 = piper.GetArmJointMsgs().joint_state.joint_4 / 1000.0
        j5 = piper.GetArmJointMsgs().joint_state.joint_5 / 1000.0
        j6 = piper.GetArmJointMsgs().joint_state.joint_6 / 1000.0
        
        max_error = max(abs(j1), abs(j2), abs(j3), abs(j4), abs(j5), abs(j6))
        
        if max_error < 1.0:
            print(f"\nMotion complete!")
            print(f"J1: {j1:.2f}°, J2: {j2:.2f}°, J3: {j3:.2f}°, J4: {j4:.2f}°, J5: {j5:.2f}°, J6: {j6:.2f}°")
            break
        
        print(f"Moving... J1: {j1:.2f}°, J2: {j2:.2f}°, J3: {j3:.2f}°, J4: {j4:.2f}°, J5: {j5:.2f}°, J6: {j6:.2f}°")
        
        if elapsed > motion_timeout:
            print("Motion timeout!")
            break
        
        time.sleep(0.2)
    
    print("\nDone! Arm is at home position.")


if __name__ == "__main__":
    main()
