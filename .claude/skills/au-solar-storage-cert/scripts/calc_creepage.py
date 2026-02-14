#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IEC 62109-1 Creepage Distance & Clearance Calculator

根据 IEC 62109-1 (Safety of power converters for photovoltaic power systems)
计算光伏逆变器的爬电距离 (Creepage Distance) 和电气间隙 (Clearance)

Usage:
    python calc_creepage.py --voltage <V> --cti <1-3> --pd <1-4> [--insulation <basic|reinforced>]

Example:
    python calc_creepage.py --voltage 1000 --cti 3 --pd 2
    python calc_creepage.py --voltage 1500 --cti 2 --pd 2 --insulation reinforced

参考标准: IEC 62109-1:2010 Section 9 - Insulation requirements
"""

import argparse
import sys
import io
from typing import Tuple, Dict

# Fix Windows console encoding for Chinese characters
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# ============================================================================
# IEC 62109-1 / IEC 60664-1 基础数据表
# ============================================================================

# 爬电距离基础值 (mm) - 基于工作电压和材料组别(CTI)
# CTI 材料组别: I (>600), II (400-600), IIIa (175-400), IIIb (<175)
# 这里简化为3组: 1=高CTI, 2=中CTI, 3=低CTI

CREEPAGE_TABLE: Dict[int, Dict[int, float]] = {
    # 电压(V): {CTI组: 基本绝缘爬电距离(mm)}
    50:  {1: 0.2, 2: 0.2, 3: 0.4},
    100: {1: 0.4, 2: 0.5, 3: 0.8},
    150: {1: 0.6, 2: 0.8, 3: 1.0},
    200: {1: 0.8, 2: 1.0, 3: 1.4},
    250: {1: 1.0, 2: 1.3, 3: 1.8},
    300: {1: 1.2, 2: 1.6, 3: 2.2},
    400: {1: 1.6, 2: 2.0, 3: 2.8},
    500: {1: 2.0, 2: 2.5, 3: 3.6},
    600: {1: 2.4, 2: 3.0, 3: 4.4},
    800: {1: 3.2, 2: 4.0, 3: 5.6},
    1000: {1: 4.0, 2: 5.0, 3: 7.0},
    1200: {1: 5.0, 2: 6.0, 3: 8.4},
    1500: {1: 6.3, 2: 7.5, 3: 10.5},
    2000: {1: 8.0, 2: 10.0, 3: 14.0},
}

# 电气间隙基础值 (mm) - 基于工作电压和污染等级
CLEARANCE_TABLE: Dict[int, Dict[int, float]] = {
    # 电压(V): {污染等级: 基本间隙(mm)}
    50:  {1: 0.1, 2: 0.2, 3: 0.4, 4: 0.8},
    100: {1: 0.2, 2: 0.4, 3: 0.8, 4: 1.2},
    150: {1: 0.3, 2: 0.6, 3: 1.0, 4: 1.6},
    200: {1: 0.4, 2: 0.8, 3: 1.4, 4: 2.0},
    300: {1: 0.6, 2: 1.2, 3: 2.0, 4: 3.0},
    400: {1: 0.8, 2: 1.6, 3: 2.6, 4: 4.0},
    600: {1: 1.2, 2: 2.4, 3: 4.0, 4: 6.0},
    800: {1: 1.6, 2: 3.2, 3: 5.0, 4: 8.0},
    1000: {1: 2.0, 2: 4.0, 3: 6.0, 4: 10.0},
    1200: {1: 2.4, 2: 4.8, 3: 7.2, 4: 12.0},
    1500: {1: 3.0, 2: 6.0, 3: 9.0, 4: 15.0},
    2000: {1: 4.0, 2: 8.0, 3: 12.0, 4: 20.0},
}

# 污染等级描述
POLLUTION_DEGREE_DESC = {
    1: "PD1 - 无污染或仅干燥非导电性污染",
    2: "PD2 - 仅非导电性污染，偶有凝露导致的短暂导电性",
    3: "PD3 - 导电性污染或干燥非导电性污染因凝露变为导电性",
    4: "PD4 - 持续导电性污染（如导电尘埃、雨雪）"
}

# CTI材料组别描述
CTI_GROUP_DESC = {
    1: "材料组I (CTI > 600V) - 如: PBT+30%GF, PA66+30%GF",
    2: "材料组II (400V ≤ CTI ≤ 600V) - 如: PC, PBT",
    3: "材料组III (CTI < 400V) - 如: ABS, 普通塑料"
}


def interpolate_voltage(voltage: int, table: Dict[int, Dict]) -> int:
    """找到最近的电压档位"""
    voltages = sorted(table.keys())
    if voltage <= voltages[0]:
        return voltages[0]
    if voltage >= voltages[-1]:
        return voltages[-1]

    for i in range(len(voltages) - 1):
        if voltages[i] <= voltage <= voltages[i + 1]:
            # 线性插值
            lower, upper = voltages[i], voltages[i + 1]
            if voltage - lower <= upper - voltage:
                return lower
            else:
                return upper
    return voltages[-1]


def calc_creepage(voltage: int, cti_group: int) -> float:
    """
    计算爬电距离

    Args:
        voltage: 工作电压 (V)
        cti_group: CTI材料组别 (1-3)

    Returns:
        基本绝缘爬电距离 (mm)
    """
    nearest_voltage = interpolate_voltage(voltage, CREEPAGE_TABLE)
    base_creepage = CREEPAGE_TABLE.get(nearest_voltage, {}).get(cti_group, 0)

    # 如果电压不正好在表中，进行线性插值
    if nearest_voltage != voltage and nearest_voltage > 0:
        voltages = sorted(CREEPAGE_TABLE.keys())
        idx = voltages.index(nearest_voltage)
        if idx > 0:
            lower_v = voltages[idx - 1]
            lower_c = CREEPAGE_TABLE[lower_v][cti_group]
            upper_c = base_creepage
            ratio = (voltage - lower_v) / (nearest_voltage - lower_v)
            base_creepage = lower_c + (upper_c - lower_c) * ratio

    return round(base_creepage, 2)


def calc_clearance(voltage: int, pollution_degree: int) -> float:
    """
    计算电气间隙

    Args:
        voltage: 工作电压 (V)
        pollution_degree: 污染等级 (1-4)

    Returns:
        基本绝缘间隙 (mm)
    """
    nearest_voltage = interpolate_voltage(voltage, CLEARANCE_TABLE)
    base_clearance = CLEARANCE_TABLE.get(nearest_voltage, {}).get(pollution_degree, 0)

    # 线性插值
    if nearest_voltage != voltage and nearest_voltage > 0:
        voltages = sorted(CLEARANCE_TABLE.keys())
        idx = voltages.index(nearest_voltage)
        if idx > 0:
            lower_v = voltages[idx - 1]
            lower_c = CLEARANCE_TABLE[lower_v][pollution_degree]
            upper_c = base_clearance
            ratio = (voltage - lower_v) / (nearest_voltage - lower_v)
            base_clearance = lower_c + (upper_c - lower_c) * ratio

    return round(base_clearance, 2)


def calculate(voltage: int, cti_group: int, pollution_degree: int,
              insulation_type: str = "basic") -> Tuple[float, float, float, float]:
    """
    计算完整的绝缘距离要求

    Returns:
        (基本爬电, 加强爬电, 基本间隙, 加强间隙)
    """
    basic_creepage = calc_creepage(voltage, cti_group)
    basic_clearance = calc_clearance(voltage, pollution_degree)

    # 加强绝缘 = 2 × 基本绝缘
    reinforced_creepage = basic_creepage * 2
    reinforced_clearance = basic_clearance * 2

    if insulation_type == "reinforced":
        return reinforced_creepage, reinforced_creepage, reinforced_clearance, reinforced_clearance

    return basic_creepage, reinforced_creepage, basic_clearance, reinforced_clearance


def print_report(voltage: int, cti_group: int, pollution_degree: int,
                 insulation_type: str = "basic"):
    """打印完整的计算报告"""
    basic_cr, reinf_cr, basic_cl, reinf_cl = calculate(
        voltage, cti_group, pollution_degree, insulation_type
    )

    print("=" * 60)
    print("    IEC 62109-1 爬电距离 & 电气间隙计算报告")
    print("=" * 60)
    print()
    print("【输入参数】")
    print(f"  工作电压:      {voltage}V DC")
    print(f"  CTI材料组:     {CTI_GROUP_DESC.get(cti_group, 'Unknown')}")
    print(f"  污染等级:      {POLLUTION_DEGREE_DESC.get(pollution_degree, 'Unknown')}")
    print(f"  绝缘类型:      {'加强绝缘' if insulation_type == 'reinforced' else '基本绝缘/附加绝缘'}")
    print()
    print("【计算结果】")
    print("-" * 60)
    print(f"  {'项目':<20} {'基本绝缘':>15} {'加强绝缘':>15}")
    print("-" * 60)
    print(f"  {'爬电距离 (mm)':<20} {basic_cr:>15.2f} {reinf_cr:>15.2f}")
    print(f"  {'电气间隙 (mm)':<20} {basic_cl:>15.2f} {reinf_cl:>15.2f}")
    print("-" * 60)
    print()

    # 设计建议
    print("【设计建议】")
    if insulation_type == "reinforced":
        required_cr = reinf_cr
        required_cl = reinf_cl
    else:
        required_cr = basic_cr
        required_cl = basic_cl

    print(f"  ✓ PCB Layout时，高压走线与低压走线最小距离: {max(required_cr, required_cl):.2f}mm")
    print(f"  ✓ 变压器/电感器绝缘要求: 加强绝缘 ≥{reinf_cr:.2f}mm")
    print(f"  ✓ 光耦隔离距离(跨过槽): ≥{reinf_cl:.2f}mm")
    print()

    # 注意事项
    print("【注意事项】")
    print("  1. 实际PCB设计建议预留20%以上余量")
    print("  2. 高海拔应用(>2000m)需按IEC 60664-1修正间隙值")
    print("  3. 材料CTI值应以实测或材料供应商数据为准")
    print("  4. 生产工艺（如阻焊层）可能影响实际爬电距离")
    print()
    print("=" * 60)

    return basic_cr, reinf_cr, basic_cl, reinf_cl


def main():
    parser = argparse.ArgumentParser(
        description="IEC 62109-1 爬电距离和电气间隙计算器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python calc_creepage.py --voltage 1000 --cti 3 --pd 2
  python calc_creepage.py --voltage 1500 --cti 2 --pd 2 --insulation reinforced
  python calc_creepage.py -v 600 -c 1 -p 3

参数说明:
  --voltage, -v    DC工作电压 (V), 如 400, 600, 1000, 1500
  --cti, -c        CTI材料组别: 1(高CTI>600), 2(中CTI 400-600), 3(低CTI<400)
  --pd, -p         污染等级: 1(清洁), 2(一般), 3(污染), 4(严重污染)
  --insulation, -i 绝缘类型: basic(基本) 或 reinforced(加强)
        """
    )

    parser.add_argument("--voltage", "-v", type=int, required=True,
                        help="DC工作电压 (V)")
    parser.add_argument("--cti", "-c", type=int, required=True, choices=[1, 2, 3],
                        help="CTI材料组别 (1-3)")
    parser.add_argument("--pd", "-p", type=int, required=True, choices=[1, 2, 3, 4],
                        help="污染等级 (1-4)")
    parser.add_argument("--insulation", "-i", type=str, default="basic",
                        choices=["basic", "reinforced"],
                        help="绝缘类型 (basic/reinforced, 默认basic)")

    args = parser.parse_args()

    # 参数验证
    if args.voltage <= 0:
        print("错误: 工作电压必须为正数")
        sys.exit(1)

    if args.voltage > 2000:
        print("警告: 电压超过2000V，建议参考IEC 62109完整标准")

    # 计算并输出报告
    print_report(args.voltage, args.cti, args.pd, args.insulation)


if __name__ == "__main__":
    main()
