"""
测试GD2ATP GUI功能
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from GD2ATP_core import CoordinateTransform, create_plot

def test_transform():
    """测试坐标变换"""
    transform = CoordinateTransform()
    transform.set_radar_position(0, 0.69118, -0.46487)
    transform.set_imu_position(-0.4163, -0.1525, -0.666)
    transform.set_target(0, 2, 1)
    
    target_in_atp = transform.get_target_in_atp()
    print(f"Target in ATP coordinates: {target_in_atp}")
    
    # 测试带参数的create_plot
    fig = create_plot(transform, single_plot=True, figsize=(10, 8))
    print("Plot created successfully with single_plot=True")
    
    # 测试带轴范围的create_plot
    fig2 = create_plot(
        transform, 
        single_plot=True,
        figsize=(10, 8),
        axis_ranges={'x': (-5, 5), 'y': (-5, 5), 'z': (-3, 5)}
    )
    print("Plot created successfully with axis_ranges")
    
    # 测试带视角的create_plot
    fig3 = create_plot(
        transform, 
        single_plot=True,
        figsize=(10, 8),
        view_angle={'elev': 30, 'azim': 60}
    )
    print("Plot created successfully with view_angle")
    
    print("\nAll tests passed!")
    return True

if __name__ == "__main__":
    test_transform()
