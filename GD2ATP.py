"""
GD2ATP Main Module
主程序入口 - 提供两种运行模式：
1. 命令行模式：直接显示3D可视化
2. GUI模式：运行交互界面 (python GD2ATP.py gui)
"""
import sys
import numpy as np

from GD2ATP_core import CoordinateTransform, create_plot


def main():
    """命令行模式"""
    print("GD2ATP Coordinate Transform Visualization")
    print("=" * 50)
    
    transform = CoordinateTransform()
    
    transform.set_radar_position(0, 0.69118, -0.46487)
    transform.set_imu_position(-0.4163, -0.1525, -0.666)
    transform.set_radar_rotation(
        np.radians(5.7),
        np.radians(2.8),
        np.radians(11.4)
    )
    transform.set_target(0, 2, 1)
    
    create_plot(transform)
    
    print("\nTransform Results:")
    target_atp = transform.get_target_in_atp()
    print(f"  Target in Radar Coord: {transform.target_in_radar}")
    print(f"  Target in ATP Coord:    {target_atp}")
    print(f"\n  Radar Position (ATP): {transform.radar_pos}")
    print(f"  IMU Position (ATP):   {transform.imu_pos}")
    
    print("\n" + "=" * 50)
    print("Coordinate Transform Formula:")
    print("  P_atp = R * P_radar + T")
    print("  Where:")
    print("    - R: Rotation matrix (from Euler angles)")
    print("    - T: Translation vector (radar position in ATP)")
    print("=" * 50)


def run_gui():
    """GUI模式"""
    from GD2ATP_gui import main as gui_main
    gui_main()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].lower() == "gui":
        run_gui()
    else:
        main()
        import matplotlib.pyplot as plt
        plt.show()
