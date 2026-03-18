#!/usr/bin/env python3
# -*-coding:utf8-*-
"""
Piper机械臂运动学分析和干涉检测
基于URDF参数计算实际干涉区域
"""

import numpy as np
from math import cos, sin, radians, degrees, sqrt, atan2, pi

# ============================================================
# Piper机械臂参数（从URDF提取）
# ============================================================

# 连杆长度 (米)
L1 = 0.123      # 基座高度
L2 = 0.28503    # 大臂长度 (link2)
L3 = 0.25075    # 小臂长度 (link3 to link4)
L4 = 0.091      # 腕部长度 (link5 to link6)
L5 = 0.1358     # 夹爪长度

# 关节偏移角度 (从URDF的rpy参数)
J2_OFFSET = -0.1359      # J2关节偏移 (约-7.79°)
J3_OFFSET = -1.7939      # J3关节偏移 (约-102.8°)

# 关节限制 (度) - 使用SDK中的限制
JOINT_LIMITS = {
    "J1": {"min": -160.0, "max": +160.0},
    "J2": {"min": -90.0,  "max": +90.0},
    "J3": {"min": -180.0, "max": +180.0},
    "J4": {"min": -180.0, "max": +180.0},
    "J5": {"min": -120.0, "max": +120.0},
    "J6": {"min": -360.0, "max": +360.0},
}


def forward_kinematics_2d(j2_deg, j3_deg):
    """
    简化的2D正运动学（只考虑J2和J3在垂直平面内的投影）
    返回：肘部位置(x, z)和末端位置(x, z)
    """
    j2_rad = radians(j2_deg)
    j3_rad = radians(j3_deg)
    
    # 肘部位置（J2关节末端）
    elbow_x = L2 * cos(j2_rad)
    elbow_z = L1 + L2 * sin(j2_rad)
    
    # 末端位置（考虑J3的影响）
    # J3相对于J2的角度
    total_angle = j2_rad + j3_rad
    end_x = elbow_x + L3 * cos(total_angle)
    end_z = elbow_z + L3 * sin(total_angle)
    
    return (elbow_x, elbow_z), (end_x, end_z)


def check_self_collision(j2_deg, j3_deg):
    """
    检查J2和J3组合是否会导致自碰撞
    基于几何分析：当小臂和大臂距离过近时发生碰撞
    """
    (elbow_x, elbow_z), (end_x, end_z) = forward_kinematics_2d(j2_deg, j3_deg)
    
    # 检查末端到基座的距离
    dist_to_base = sqrt(end_x**2 + end_z**2)
    
    # 检查末端高度
    if end_z < 0:
        return True, "末端低于基座平面"
    
    # 检查小臂是否与基座碰撞
    if end_z < L1 * 0.5 and abs(end_x) < 0.15:
        return True, "小臂可能碰撞基座"
    
    # 检查J2和J3的角度组合是否导致折叠
    # 当J2向下倾斜且J3向上折叠时，可能发生碰撞
    if j2_deg < -60 and j3_deg > 90:
        return True, "J2 < -60° 且 J3 > 90°，大臂小臂可能碰撞"
    
    # 当J2向上倾斜且J3向下折叠时
    if j2_deg > 60 and j3_deg < -90:
        return True, "J2 > 60° 且 J3 < -90°，大臂小臂可能碰撞"
    
    return False, "安全"


def analyze_workspace():
    """分析工作空间和干涉区域"""
    print("="*70)
    print("Piper机械臂运动学分析")
    print("="*70)
    
    print("\n连杆参数:")
    print(f"  基座高度 L1 = {L1*1000:.1f} mm")
    print(f"  大臂长度 L2 = {L2*1000:.1f} mm")
    print(f"  小臂长度 L3 = {L3*1000:.1f} mm")
    print(f"  腕部长度 L4 = {L4*1000:.1f} mm")
    print(f"  夹爪长度 L5 = {L5*1000:.1f} mm")
    print(f"  最大伸展距离 = {(L2+L3+L4+L5)*1000:.1f} mm")
    
    print("\n关节限制:")
    for joint, limits in JOINT_LIMITS.items():
        print(f"  {joint}: {limits['min']:+.0f}° ~ {limits['max']:+.0f}°")


def find_interference_regions():
    """扫描并找出干涉区域"""
    print("\n" + "="*70)
    print("干涉区域扫描")
    print("="*70)
    
    interference_points = []
    
    # 扫描J2和J3的组合
    j2_range = np.arange(-90, 91, 5)
    j3_range = np.arange(-180, 181, 10)
    
    for j2 in j2_range:
        for j3 in j3_range:
            collision, reason = check_self_collision(j2, j3)
            if collision:
                interference_points.append((j2, j3, reason))
    
    # 分析干涉区域
    print(f"\n发现 {len(interference_points)} 个潜在干涉配置点")
    
    # 找出干涉边界
    if interference_points:
        j2_values = [p[0] for p in interference_points]
        j3_values = [p[1] for p in interference_points]
        
        print(f"\nJ2 干涉范围: {min(j2_values):.0f}° ~ {max(j2_values):.0f}°")
        print(f"J3 干涉范围: {min(j3_values):.0f}° ~ {max(j3_values):.0f}°")
    
    return interference_points


def generate_interference_rules():
    """根据运动学分析生成干涉规则"""
    print("\n" + "="*70)
    print("推荐的干涉检测规则")
    print("="*70)
    
    rules = [
        {
            "name": "大臂小臂碰撞-向下折叠",
            "condition": "J2 < -60° 且 J3 > 90°",
            "description": "当J2向下倾斜超过60°且J3向上折叠超过90°时，大臂和小臂可能碰撞"
        },
        {
            "name": "大臂小臂碰撞-向上折叠",
            "condition": "J2 > 60° 且 J3 < -90°",
            "description": "当J2向上倾斜超过60°且J3向下折叠超过90°时，大臂和小臂可能碰撞"
        },
        {
            "name": "末端过低风险",
            "condition": "J2 < -70° 且 |J3| < 30°",
            "description": "当J2大幅向下倾斜且J3接近伸直时，末端可能碰撞工作台"
        },
        {
            "name": "极限折叠警告",
            "condition": "|J2| > 75° 且 |J3| > 120°",
            "description": "J2和J3同时处于极限位置附近，机械臂过度折叠"
        },
    ]
    
    print("\n推荐的INTERFERENCE_RULES配置:\n")
    print("INTERFERENCE_RULES = [")
    for rule in rules:
        print(f'    {{')
        print(f'        "name": "{rule["name"]}",')
        print(f'        "condition": lambda j: {rule["condition"].replace("且", " and ").replace("|J", "abs(j").replace("°", "")},')
        print(f'        "warning": "{rule["description"]}"')
        print(f'    }},')
    print("]")
    
    return rules


def test_specific_configurations():
    """测试特定配置"""
    print("\n" + "="*70)
    print("特定配置测试")
    print("="*70)
    
    test_cases = [
        {"J1": 0, "J2": -45, "J3": 45, "desc": "原J2-J3碰撞规则测试"},
        {"J1": 0, "J2": 60, "J3": -60, "desc": "J2>60且J3<-60测试"},
        {"J1": 0, "J2": 80, "J3": -80, "desc": "极限折叠测试"},
        {"J1": 0, "J2": -70, "J3": 0, "desc": "末端过低测试"},
        {"J1": 90, "J2": 45, "J3": -30, "desc": "正常工作位置"},
    ]
    
    for tc in test_cases:
        collision, reason = check_self_collision(tc["J2"], tc["J3"])
        status = "❌ 碰撞风险" if collision else "✅ 安全"
        print(f"\n{tc['desc']}:")
        print(f"  J2={tc['J2']}°, J3={tc['J3']}° -> {status}")
        if collision:
            print(f"  原因: {reason}")


def main():
    analyze_workspace()
    find_interference_regions()
    generate_interference_rules()
    test_specific_configurations()
    
    print("\n" + "="*70)
    print("分析完成！")
    print("="*70)


if __name__ == "__main__":
    main()
