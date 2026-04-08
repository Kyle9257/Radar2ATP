"""
测试GD2ATP 新功能（JSON保存/加载 和 设备尺寸）
"""
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from GD2ATP_core import CoordinateTransform, create_plot

def test_json_save_load():
    """测试JSON保存和加载功能"""
    print("=" * 60)
    print("测试1: JSON保存/加载功能")
    print("=" * 60)
    
    transform = CoordinateTransform()
    transform.set_radar_position(0, 0.69118, -0.46487)
    transform.set_imu_position(-0.4163, -0.1525, -0.666)
    transform.set_radar_rotation(0.1, 0.05, 0.08)
    transform.set_target(0, 2, 1)
    transform.set_atp_size(0.5, 0.4, 0.6)
    transform.set_imu_size(0.2, 0.25, 0.3)
    transform.set_radar_size(0.35, 0.28, 0.4)
    
    test_file = 'test_config.json'
    
    # 保存到JSON
    transform.save_to_json(test_file)
    print(f"✓ 已保存配置到 {test_file}")
    
    # 读取JSON内容
    with open(test_file, 'r', encoding='utf-8') as f:
        saved_data = json.load(f)
    print(f"✓ JSON文件内容:")
    print(json.dumps(saved_data, indent=2, ensure_ascii=False))
    
    # 创建新的transform对象并加载
    transform2 = CoordinateTransform()
    transform2.load_from_json(test_file)
    print(f"✓ 已从 {test_file} 加载配置")
    
    # 验证数据一致性
    assert abs(transform.radar_pos[0] - transform2.radar_pos[0]) < 1e-6, "雷达位置X不一致"
    assert abs(transform.radar_pos[1] - transform2.radar_pos[1]) < 1e-6, "雷达位置Y不一致"
    assert abs(transform.radar_pos[2] - transform2.radar_pos[2]) < 1e-6, "雷达位置Z不一致"
    assert transform.atp_size == transform2.atp_size, "ATP尺寸不一致"
    assert transform.imu_size == transform2.imu_size, "IMU尺寸不一致"
    assert transform.radar_size == transform2.radar_size, "雷达尺寸不一致"
    print(f"✓ 数据一致性验证通过")
    
    # 清理测试文件
    os.remove(test_file)
    print(f"✓ 清理测试文件")
    
    print("\n测试1 通过!\n")
    return True

def test_device_sizes():
    """测试设备尺寸功能"""
    print("=" * 60)
    print("测试2: 设备尺寸功能")
    print("=" * 60)
    
    transform = CoordinateTransform()
    
    # 设置自定义尺寸
    transform.set_atp_size(0.6, 0.5, 0.7)
    transform.set_imu_size(0.3, 0.25, 0.35)
    transform.set_radar_size(0.4, 0.35, 0.45)
    
    print(f"ATP尺寸: {transform.atp_size}")
    print(f"IMU尺寸: {transform.imu_size}")
    print(f"雷达尺寸: {transform.radar_size}")
    
    assert transform.atp_size == {'length': 0.6, 'width': 0.5, 'height': 0.7}, "ATP尺寸设置错误"
    assert transform.imu_size == {'length': 0.3, 'width': 0.25, 'height': 0.35}, "IMU尺寸设置错误"
    assert transform.radar_size == {'length': 0.4, 'width': 0.35, 'height': 0.45}, "雷达尺寸设置错误"
    
    print(f"✓ 尺寸设置验证通过")
    
    # 测试绘图（使用自定义尺寸）
    fig = create_plot(transform, figsize=(10, 8), single_plot=True)
    print(f"✓ 使用自定义尺寸创建绘图成功")
    
    print("\n测试2 通过!\n")
    return True

def test_size_in_json():
    """测试尺寸参数在JSON中的保存和加载"""
    print("=" * 60)
    print("测试3: 尺寸参数在JSON中的保存和加载")
    print("=" * 60)
    
    transform = CoordinateTransform()
    transform.set_atp_size(0.8, 0.9, 1.0)
    transform.set_imu_size(0.15, 0.18, 0.2)
    transform.set_radar_size(0.5, 0.55, 0.6)
    
    test_file = 'test_sizes.json'
    transform.save_to_json(test_file)
    
    with open(test_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"保存的尺寸数据:")
    print(f"  ATP: {data['atp_size']}")
    print(f"  IMU: {data['imu_size']}")
    print(f"  Radar: {data['radar_size']}")
    
    transform2 = CoordinateTransform()
    transform2.load_from_json(test_file)
    
    assert transform.atp_size == transform2.atp_size, "ATP尺寸不一致"
    assert transform.imu_size == transform2.imu_size, "IMU尺寸不一致"
    assert transform.radar_size == transform2.radar_size, "雷达尺寸不一致"
    print(f"✓ 尺寸数据一致性验证通过")
    
    os.remove(test_file)
    print(f"✓ 清理测试文件")
    
    print("\n测试3 通过!\n")
    return True

if __name__ == "__main__":
    try:
        test_json_save_load()
        test_device_sizes()
        test_size_in_json()
        
        print("=" * 60)
        print("所有测试通过! ✓")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
