"""
GD2ATP Core Module
坐标转换核心模块 - 包含所有坐标变换和3D绘图逻辑
"""
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.patches import FancyBboxPatch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import json
import os


class CoordinateTransform:
    """坐标变换类"""
    
    def __init__(self):
        self.radar_pos = np.array([0, 0, 0])  # 雷达到ATP的位移
        self.imu_pos = np.array([0, 0, 0])    # 惯导到ATP的位移
        
        # 旋转角（弧度）
        self.r2o_rx = 0  # 俯仰角
        self.r2o_ry = 0  # 横滚角
        self.r2o_rz = 0  # 航向角
        
        self.r2i_rx = 0  # 惯导俯仰角
        self.r2i_ry = 0  # 惯导横滚角
        self.r2i_rz = 0  # 惯导航向角
        
        # 目标在雷达坐标系中的位置
        self.target_in_radar = np.array([0, 2, 1])
        
        # 设备尺寸（长、宽、高）
        self.radar_size = {'length': 0.3, 'width': 0.3, 'height': 0.3}
        self.imu_size = {'length': 0.25, 'width': 0.25, 'height': 0.25}
        self.atp_size = {'length': 0.4, 'width': 0.4, 'height': 0.4}
        self.vehicle_size = {'length': 4.0, 'width': 2.0, 'height': 0.6}
        self.device_size = {'length': 0.6, 'width': 0.6, 'height': 0.8}
        
        # 车辆位置和旋转
        self.vehicle_pos = np.array([0, 0, 0])
        self.vehicle_rx = 0
        self.vehicle_ry = 0
        self.vehicle_rz = 0
        
        # Device位置（相对于车辆中心）
        self.device_pos = np.array([0, 0, 0])
        
        # 图形和坐标轴引用
        self.fig = None
        self.ax1 = None
        self.ax2 = None
    
    def set_radar_position(self, x, y, z):
        """设置雷达到ATP的位移"""
        self.radar_pos = np.array([x, y, z])
    
    def set_imu_position(self, x, y, z):
        """设置惯导到ATP的位移"""
        self.imu_pos = np.array([x, y, z])
    
    def set_radar_rotation(self, rx, ry, rz):
        """设置雷达到ATP的旋转角（弧度）"""
        self.r2o_rx = rx
        self.r2o_ry = ry
        self.r2o_rz = rz
    
    def set_imu_rotation(self, rx, ry, rz):
        """设置惯导到ATP的旋转角（弧度）"""
        self.r2i_rx = rx
        self.r2i_ry = ry
        self.r2i_rz = rz
    
    def set_target(self, x, y, z):
        """设置目标在雷达坐标系中的位置"""
        self.target_in_radar = np.array([x, y, z])
    
    def set_radar_size(self, length, width, height):
        """设置雷达尺寸"""
        self.radar_size = {'length': length, 'width': width, 'height': height}
    
    def set_imu_size(self, length, width, height):
        """设置IMU尺寸"""
        self.imu_size = {'length': length, 'width': width, 'height': height}
    
    def set_atp_size(self, length, width, height):
        """设置ATP尺寸"""
        self.atp_size = {'length': length, 'width': width, 'height': height}
    
    def set_vehicle_size(self, length, width, height):
        """设置车辆尺寸"""
        self.vehicle_size = {'length': length, 'width': width, 'height': height}
    
    def set_vehicle_position(self, x, y, z):
        """设置车辆位置"""
        self.vehicle_pos = np.array([x, y, z])
    
    def set_vehicle_rotation(self, rx, ry, rz):
        """设置车辆旋转角（弧度）"""
        self.vehicle_rx = rx
        self.vehicle_ry = ry
        self.vehicle_rz = rz
    
    def set_device_size(self, length, width, height):
        """设置Device尺寸"""
        self.device_size = {'length': length, 'width': width, 'height': height}
    
    def set_device_position(self, x, y, z):
        """设置Device位置（相对于车辆中心）"""
        self.device_pos = np.array([x, y, z])
    
    def build_rotation_matrix(self, rx, ry, rz):
        """构建欧拉角旋转矩阵 (顺序: Rz * Ry * Rx)"""
        # Rx - 绕X轴旋转
        Rx = np.array([
            [1, 0, 0],
            [0, np.cos(rx), -np.sin(rx)],
            [0, np.sin(rx), np.cos(rx)]
        ])
        # Ry - 绕Y轴旋转
        Ry = np.array([
            [np.cos(ry), 0, np.sin(ry)],
            [0, 1, 0],
            [-np.sin(ry), 0, np.cos(ry)]
        ])
        # Rz - 绕Z轴旋转
        Rz = np.array([
            [np.cos(rz), -np.sin(rz), 0],
            [np.sin(rz), np.cos(rz), 0],
            [0, 0, 1]
        ])
        return Rz @ Ry @ Rx
    
    def transform_point(self, coord, translation, rotation):
        """将点从雷达坐标系转换到ATP坐标系"""
        return rotation @ coord + translation
    
    def get_radar_rotation_matrix(self):
        """获取雷达到ATP的旋转矩阵"""
        return self.build_rotation_matrix(self.r2o_rx, self.r2o_ry, self.r2o_rz)
    
    def get_target_in_atp(self):
        """获取目标在ATP坐标系中的位置"""
        R = self.get_radar_rotation_matrix()
        return self.transform_point(self.target_in_radar, self.radar_pos, R)
    
    def get_target_in_world(self):
        """获取目标在世界坐标系中的位置（等同于ATP坐标系）"""
        return self.get_target_in_atp()
    
    def to_dict(self):
        """将参数转换为字典"""
        return {
            'radar_translation': self.radar_pos.tolist(),
            'radar_rotation_deg': [np.degrees(self.r2o_rx), np.degrees(self.r2o_ry), np.degrees(self.r2o_rz)],
            'imu_translation': self.imu_pos.tolist(),
            'imu_rotation_deg': [np.degrees(self.r2i_rx), np.degrees(self.r2i_ry), np.degrees(self.r2i_rz)],
            'target_radar': self.target_in_radar.tolist(),
            'vehicle_size': self.vehicle_size,
            'device_size': self.device_size,
            'radar_size': self.radar_size,
            'imu_size': self.imu_size,
            'atp_size': self.atp_size,
            'vehicle_translation': self.vehicle_pos.tolist(),
            'vehicle_rotation_deg': [np.degrees(self.vehicle_rx), np.degrees(self.vehicle_ry), np.degrees(self.vehicle_rz)],
        }
    
    def from_dict(self, data):
        """从字典加载参数"""
        if 'radar_translation' in data:
            self.radar_pos = np.array(data['radar_translation'])
        if 'radar_rotation_deg' in data:
            rot = data['radar_rotation_deg']
            self.r2o_rx, self.r2o_ry, self.r2o_rz = np.radians(rot[0]), np.radians(rot[1]), np.radians(rot[2])
        if 'imu_translation' in data:
            self.imu_pos = np.array(data['imu_translation'])
        if 'imu_rotation_deg' in data:
            rot = data['imu_rotation_deg']
            self.r2i_rx, self.r2i_ry, self.r2i_rz = np.radians(rot[0]), np.radians(rot[1]), np.radians(rot[2])
        if 'target_radar' in data:
            self.target_in_radar = np.array(data['target_radar'])
        if 'vehicle_size' in data:
            self.vehicle_size = data['vehicle_size']
        if 'device_size' in data:
            self.device_size = data['device_size']
        if 'radar_size' in data:
            self.radar_size = data['radar_size']
        if 'imu_size' in data:
            self.imu_size = data['imu_size']
        if 'atp_size' in data:
            self.atp_size = data['atp_size']
        if 'vehicle_translation' in data:
            self.vehicle_pos = np.array(data['vehicle_translation'])
        if 'vehicle_rotation_deg' in data:
            rot = data['vehicle_rotation_deg']
            self.vehicle_rx, self.vehicle_ry, self.vehicle_rz = np.radians(rot[0]), np.radians(rot[1]), np.radians(rot[2])
    
    def save_to_json(self, filepath):
        """保存参数到JSON文件"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=4, ensure_ascii=False)
    
    def load_from_json(self, filepath):
        """从JSON文件加载参数"""
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.from_dict(data)
            return True
        return False


def draw_coordinate_system(ax, origin, color, label, size=0.3, rotation=None):
    """绘制局部坐标系（支持旋转）
    
    Args:
        ax: matplotlib 3D轴对象
        origin: 原点位置 [x, y, z]
        color: 颜色
        label: 标签文本
        size: 坐标轴长度
        rotation: 旋转矩阵（3x3 numpy数组），如果为None则不旋转
    """
    if rotation is not None:
        unit_x = rotation @ np.array([size, 0, 0])
        unit_y = rotation @ np.array([0, size, 0])
        unit_z = rotation @ np.array([0, 0, size])
        
        ax.quiver(origin[0], origin[1], origin[2], unit_x[0], unit_x[1], unit_x[2], 
                  color='red', arrow_length_ratio=0.1, alpha=0.9, linewidth=2.5)
        ax.quiver(origin[0], origin[1], origin[2], unit_y[0], unit_y[1], unit_y[2], 
                  color='green', arrow_length_ratio=0.1, alpha=0.9, linewidth=2.5)
        ax.quiver(origin[0], origin[1], origin[2], unit_z[0], unit_z[1], unit_z[2], 
                  color='blue', arrow_length_ratio=0.1, alpha=0.9, linewidth=2.5)
        
        ax.text(origin[0]+unit_x[0], origin[1]+unit_x[1], origin[2]+unit_x[2], 
                f'{label}X', color='red', fontsize=9, fontweight='bold')
        ax.text(origin[0]+unit_y[0], origin[1]+unit_y[1], origin[2]+unit_y[2], 
                f'{label}Y', color='green', fontsize=9, fontweight='bold')
        ax.text(origin[0]+unit_z[0], origin[1]+unit_z[1], origin[2]+unit_z[2], 
                f'{label}Z', color='blue', fontsize=9, fontweight='bold')
    else:
        ax.quiver(origin[0], origin[1], origin[2], size, 0, 0, 
                  color='red', arrow_length_ratio=0.1, alpha=0.9, linewidth=2.5)
        ax.quiver(origin[0], origin[1], origin[2], 0, size, 0, 
                  color='green', arrow_length_ratio=0.1, alpha=0.9, linewidth=2.5)
        ax.quiver(origin[0], origin[1], origin[2], 0, 0, size, 
                  color='blue', arrow_length_ratio=0.1, alpha=0.9, linewidth=2.5)
        
        ax.text(origin[0]+size, origin[1], origin[2], f'{label}X', color='red', fontsize=9, fontweight='bold')
        ax.text(origin[0], origin[1]+size, origin[2], f'{label}Y', color='green', fontsize=9, fontweight='bold')
        ax.text(origin[0], origin[1], origin[2]+size, f'{label}Z', color='blue', fontsize=9, fontweight='bold')


def draw_cube(ax, center, size_dict, color, label, show_label=True, rotation=np.eye(3)):
    """绘制立方体表示设备
    
    Args:
        ax: matplotlib 3D轴对象
        center: 中心位置 [x, y, z]
        size_dict: 尺寸字典 {'length': l, 'width': w, 'height': h}
        color: 填充颜色
        label: 标签文本
        show_label: 是否显示设备标签（通过图例显示，不在设备附近显示）
        rotation: 旋转矩阵（可选）
    """
    l = size_dict.get('length', 0.3)
    w = size_dict.get('width', 0.3)
    h = size_dict.get('height', 0.3)
    
    l_half = l / 2
    w_half = w / 2
    h_half = h / 2
    
    local_vertices = np.array([
        [-l_half, -w_half, -h_half],
        [ l_half, -w_half, -h_half],
        [ l_half,  w_half, -h_half],
        [-l_half,  w_half, -h_half],
        [-l_half, -w_half,  h_half],
        [ l_half, -w_half,  h_half],
        [ l_half,  w_half,  h_half],
        [-l_half,  w_half,  h_half]
    ])
    
    vertices = np.array([rotation @ v + center for v in local_vertices])
    
    faces = [
        [vertices[0], vertices[1], vertices[2], vertices[3]],
        [vertices[4], vertices[5], vertices[6], vertices[7]],
        [vertices[0], vertices[1], vertices[5], vertices[4]],
        [vertices[2], vertices[3], vertices[7], vertices[6]],
        [vertices[0], vertices[3], vertices[7], vertices[4]],
        [vertices[1], vertices[2], vertices[6], vertices[5]]
    ]
    collection = Poly3DCollection(faces, alpha=0.35, facecolor=color, edgecolor='black', linewidth=1.5)
    ax.add_collection3d(collection)


def draw_cylinder(ax, center, radius, height, color, rotation=np.eye(3)):
    """绘制圆柱体（用于车轮）
    
    Args:
        ax: matplotlib 3D轴对象
        center: 中心位置 [x, y, z]
        radius: 圆柱半径
        height: 圆柱高度（宽度）
        color: 颜色
        rotation: 旋转矩阵
    """
    theta = np.linspace(0, 2*np.pi, 24)
    z = np.linspace(-height/2, height/2, 8)
    theta_grid, z_grid = np.meshgrid(theta, z)
    x_grid = radius * np.cos(theta_grid)
    y_grid = radius * np.sin(theta_grid)
    
    for i in range(len(z)-1):
        z_slice = [z[i], z[i+1]]
        for j in range(len(theta)):
            t1 = theta[j]
            t2 = theta[(j+1) % len(theta)]
            
            pts = np.array([
                [radius*np.cos(t1), radius*np.sin(t1), z_slice[0]],
                [radius*np.cos(t2), radius*np.sin(t2), z_slice[0]],
                [radius*np.cos(t2), radius*np.sin(t2), z_slice[1]],
                [radius*np.cos(t1), radius*np.sin(t1), z_slice[1]]
            ])
            
            for k in range(4):
                pts[k] = rotation @ pts[k] + center
            
            verts = [[pts[0], pts[1], pts[2], pts[3]]]
            collection = Poly3DCollection(verts, alpha=0.5, facecolor=color, edgecolor='darkgray', linewidth=0.5)
            ax.add_collection3d(collection)
    
    top_circle = np.array([[radius*np.cos(t), radius*np.sin(t), height/2] for t in theta])
    bottom_circle = np.array([[radius*np.cos(t), radius*np.sin(t), -height/2] for t in theta])
    for i in range(len(theta)):
        top_circle[i] = rotation @ top_circle[i] + center
        bottom_circle[i] = rotation @ bottom_circle[i] + center
    
    top_verts = [top_circle.tolist()]
    bottom_verts = [bottom_circle.tolist()]
    
    collection_top = Poly3DCollection(top_verts, alpha=0.5, facecolor=color, edgecolor='darkgray', linewidth=0.5)
    collection_bottom = Poly3DCollection(bottom_verts, alpha=0.5, facecolor=color, edgecolor='darkgray', linewidth=0.5)
    ax.add_collection3d(collection_top)
    ax.add_collection3d(collection_bottom)


def draw_truck(ax, position=np.array([0, 0, 0]), rotation=np.eye(3), 
               size={'length': 4.0, 'width': 2.0, 'height': 0.6},
               device_size={'length': 0.6, 'width': 0.6, 'height': 0.8}):
    """绘制车辆（简化为单个长方体）
    
    车辆结构：
    - 车身（单个长方体）
    - 左右两侧车轮（位于距离边缘1/5位置）
    - 车身上的Device设备
    
    Args:
        ax: matplotlib 3D轴对象
        position: 车辆位置（ATP坐标系中的位置）
        rotation: 车辆旋转矩阵
        size: 车辆尺寸 {'length': 长(沿Y轴), 'width': 宽(沿X轴), 'height': 高(沿Z轴)}
        device_size: Device尺寸
    
    坐标系说明：
    - 车辆沿Y轴放置：车长（length）沿Y轴，车宽（width）沿X轴，车高（height）沿Z轴
    - Y轴正方向为车尾，Y轴负方向为车头
    - 车辆绕Z轴旋转（偏航角）改变朝向
    """
    truck_color = 'steelblue'
    wheel_color = 'dimgray'
    device_color = 'coral'
    
    truck_length = size['length']
    truck_width = size['width']
    truck_height = size['height']
    
    def transform_point(p):
        return rotation @ p + position
    
    def get_wheel_rotation():
        wheel_ry = np.pi / 2
        Ry = np.array([
            [np.cos(wheel_ry), 0, np.sin(wheel_ry)],
            [0, 1, 0],
            [-np.sin(wheel_ry), 0, np.cos(wheel_ry)]
        ])
        return Ry @ rotation
    
    truck_pos = np.array([0, 0, truck_height/2])
    
    wheel_radius = 0.35
    wheel_width_x = 0.3
    wheel_x_offset = truck_width/2 + wheel_width_x/2
    wheel_y_positions = [-truck_length/2 + truck_length/5, truck_length/2 - truck_length/5]
    
    wheel_positions = []
    for y in wheel_y_positions:
        wheel_positions.append(np.array([wheel_x_offset, y, wheel_radius]))
        wheel_positions.append(np.array([-wheel_x_offset, y, wheel_radius]))
    
    draw_cube(ax, transform_point(truck_pos), 
              {'length': truck_width, 'width': truck_length, 'height': truck_height}, 
              truck_color, 'Vehicle')
    
    wheel_rot = get_wheel_rotation()
    for wheel_pos in wheel_positions:
        draw_cylinder(ax, transform_point(wheel_pos), wheel_radius, wheel_width_x, wheel_color, wheel_rot)
    
    device_pos = np.array([0, 0, truck_height + device_size['height']/2])
    draw_cube(ax, transform_point(device_pos), device_size, device_color, 'Device')
    
    coord_size = max(truck_length, truck_width, truck_height) * 0.3
    draw_coordinate_system(ax, transform_point(np.array([0, 0, 0.1])), 'black', 'Vehicle', coord_size, rotation)


def create_plot(transform: CoordinateTransform, figsize=(18, 10), 
                axis_ranges=None, view_angle=None, single_plot=True):
    """创建3D绘图
    
    Args:
        transform: CoordinateTransform对象
        figsize: 图形大小
        axis_ranges: 坐标轴范围字典，格式为 {'x': (xmin, xmax), 'y': (ymin, ymax), 'z': (zmin, zmax)}
                   如果为None，则自动计算
        view_angle: 视角字典，格式为 {'elev': elevation, 'azim': azimuth}
                   如果为None，则使用默认视角
        single_plot: 是否只显示3D图（True用于GUI），False则显示左右双图
    """
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.rcParams['axes.unicode_minus'] = False
    
    # 清理旧的坐标轴引用
    transform.ax1 = None
    transform.ax2 = None
    
    fig = plt.figure(figsize=figsize)
    
    if single_plot:
        fig.suptitle('Radar, ATP, IMU Spatial Position and Coordinate Transformation', 
                     fontsize=16, fontweight='bold')
        ax1 = fig.add_subplot(111, projection='3d')
        ax2 = None
    else:
        ax1 = fig.add_subplot(121, projection='3d')
        ax2 = fig.add_subplot(122)
        ax2.axis('off')
        fig.suptitle('Radar, ATP, IMU Spatial Position and Coordinate Transformation', 
                     fontsize=16, fontweight='bold')
    
    # ATP原点 = 坐标系原点
    atp_pos = np.array([0, 0, 0])
    
    # 获取设备尺寸
    atp_size = transform.atp_size
    imu_size = transform.imu_size
    radar_size = transform.radar_size
    vehicle_size = transform.vehicle_size
    device_size = transform.device_size
    
    # 获取旋转矩阵
    imu_rotation = transform.build_rotation_matrix(transform.r2i_rx, transform.r2i_ry, transform.r2i_rz)
    radar_rotation = transform.build_rotation_matrix(transform.r2o_rx, transform.r2o_ry, transform.r2o_rz)
    vehicle_rotation = transform.build_rotation_matrix(transform.vehicle_rx, transform.vehicle_ry, transform.vehicle_rz)
    
    # 绘制ATP坐标系（坐标原点）
    draw_cube(ax1, atp_pos, atp_size, 'gold', 'ATP')
    draw_coordinate_system(ax1, atp_pos, 'blue', 'ATP', max(atp_size['length'], atp_size['width'], atp_size['height']) * 2)
    
    # 车辆位置（vehicle_pos是相对于ATP的位置）
    vehicle_pos = transform.vehicle_pos
    draw_truck(ax1, vehicle_pos, vehicle_rotation, vehicle_size, device_size)
    
    # 惯导位置（imu_pos是相对于ATP的位置）
    imu_pos = transform.imu_pos
    draw_cube(ax1, imu_pos, imu_size, 'lightblue', 'IMU')
    coord_size = max(imu_size['length'], imu_size['width'], imu_size['height']) * 2
    draw_coordinate_system(ax1, imu_pos, 'gray', 'IMU', coord_size, rotation=imu_rotation)
    
    # 雷达位置（radar_pos是相对于ATP的位置）
    radar_pos = transform.radar_pos
    draw_cube(ax1, radar_pos, radar_size, 'lightcoral', 'Radar')
    coord_size = max(radar_size['length'], radar_size['width'], radar_size['height']) * 2
    draw_coordinate_system(ax1, radar_pos, 'gray', 'Radar', coord_size, rotation=radar_rotation)
    
    # 目标位置
    target_world_pos = transform.get_target_in_world()
    target_in_radar = transform.target_in_radar
    
    # 绘制连接线（从ATP到IMU和Radar）
    ax1.plot3D([atp_pos[0], imu_pos[0]], [atp_pos[1], imu_pos[1]], [atp_pos[2], imu_pos[2]], 
               color='purple', linestyle='--', linewidth=2, alpha=0.5)
    ax1.plot3D([atp_pos[0], radar_pos[0]], [atp_pos[1], radar_pos[1]], [atp_pos[2], radar_pos[2]], 
               color='orange', linestyle='--', linewidth=2, alpha=0.5)
    
    # 绘制目标
    ax1.scatter(*target_world_pos, color='purple', s=200, marker='*', zorder=10)
    
    # ATP向量（从ATP指向目标）
    ax1.quiver(atp_pos[0], atp_pos[1], atp_pos[2],
               target_world_pos[0] - atp_pos[0], 
               target_world_pos[1] - atp_pos[1], 
               target_world_pos[2] - atp_pos[2],
               color='blue', arrow_length_ratio=0.1, alpha=0.9, linewidth=3)
    
    mid_atp = (atp_pos + target_world_pos) / 2
    ax1.text(mid_atp[0], mid_atp[1], mid_atp[2], 
             f'ATP: ({target_world_pos[0]:.2f}, {target_world_pos[1]:.2f}, {target_world_pos[2]:.2f})', 
             color='blue', fontsize=9, fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    # 雷达向量（从雷达指向目标）
    radar_to_target = target_world_pos - radar_pos
    ax1.quiver(radar_pos[0], radar_pos[1], radar_pos[2], 
               radar_to_target[0], radar_to_target[1], radar_to_target[2],
               color='red', arrow_length_ratio=0.1, alpha=0.9, linewidth=3)
    
    mid_radar = (radar_pos + target_world_pos) / 2
    ax1.text(mid_radar[0], mid_radar[1], mid_radar[2], 
             f'Radar: ({target_in_radar[0]:.2f}, {target_in_radar[1]:.2f}, {target_in_radar[2]:.2f})', 
             color='red', fontsize=9, fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    # 创建图例（设备用不同颜色标识）
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker='s', color='w', markerfacecolor='gold', markersize=15, label='ATP', markeredgecolor='black'),
        Line2D([0], [0], marker='s', color='w', markerfacecolor='lightblue', markersize=15, label='IMU', markeredgecolor='black'),
        Line2D([0], [0], marker='s', color='w', markerfacecolor='lightcoral', markersize=15, label='Radar', markeredgecolor='black'),
        Line2D([0], [0], marker='*', color='w', markerfacecolor='purple', markersize=15, label='Target'),
        Line2D([0], [0], color='blue', linewidth=3, label='ATP Vector'),
        Line2D([0], [0], color='red', linewidth=3, label='Radar Vector'),
    ]
    ax1.legend(handles=legend_elements, loc='upper left', fontsize=10, framealpha=0.9)
    
    # 设置坐标轴
    ax1.set_xlabel('X (m)', fontsize=11, labelpad=10)
    ax1.set_ylabel('Y (m)', fontsize=11, labelpad=10)
    ax1.set_zlabel('Z (m)', fontsize=11, labelpad=10)
    ax1.set_title('Equipment Spatial Position', fontsize=12, fontweight='bold', pad=15)
    
    # 设置坐标范围
    if axis_ranges is not None:
        if 'x' in axis_ranges and axis_ranges['x'] is not None:
            ax1.set_xlim(axis_ranges['x'])
        if 'y' in axis_ranges and axis_ranges['y'] is not None:
            ax1.set_ylim(axis_ranges['y'])
        if 'z' in axis_ranges and axis_ranges['z'] is not None:
            ax1.set_zlim(axis_ranges['z'])
    else:
        all_points = np.vstack([atp_pos, imu_pos, radar_pos, target_world_pos.reshape(1, -1)])
        max_range = max(abs(all_points).max() * 1.5, 2.0)
        ax1.set_xlim([-max_range, max_range])
        ax1.set_ylim([-max_range, max_range])
        ax1.set_zlim([-max_range, max_range])
    
    ax1.grid(True, alpha=0.3)
    
    # 设置视角
    if view_angle is not None:
        elev = view_angle.get('elev', 25)
        azim = view_angle.get('azim', 45)
    else:
        elev, azim = 25, 45
    ax1.view_init(elev=elev, azim=azim)
    
    # 右侧参数显示（仅在非单图模式时显示）
    if ax2 is not None:
        ax2.set_xlim(0, 1)
        ax2.set_ylim(0, 1)
        ax2.set_title('Transform Parameters', fontsize=12, fontweight='bold', y=0.98)
        
        params_text = f"""
Radar to ATP Transform (r2o):
  Translation:
    r2o_x = {transform.radar_pos[0]:.4f} m
    r2o_y = {transform.radar_pos[1]:.4f} m
    r2o_z = {transform.radar_pos[2]:.4f} m
  Rotation (rad):
    r2o_rx = {transform.r2o_rx:.4f}
    r2o_ry = {transform.r2o_ry:.4f}
    r2o_rz = {transform.r2o_rz:.4f}

IMU to ATP Transform:
  Translation:
    imu_x = {transform.imu_pos[0]:.4f} m
    imu_y = {transform.imu_pos[1]:.4f} m
    imu_z = {transform.imu_pos[2]:.4f} m
  Rotation (rad):
    imu_rx = {transform.r2i_rx:.4f}
    imu_ry = {transform.r2i_ry:.4f}
    imu_rz = {transform.r2i_rz:.4f}

Target Position:
  In Radar Coord: ({target_in_radar[0]:.2f}, {target_in_radar[1]:.2f}, {target_in_radar[2]:.2f})
  In ATP Coord:    ({target_world_pos[0]:.2f}, {target_world_pos[1]:.2f}, {target_world_pos[2]:.2f})
"""
        
        ax2.text(0.5, 0.5, params_text, transform=ax2.transData, fontsize=10,
                 ha='center', va='center', fontfamily='monospace',
                 bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))
    
    plt.tight_layout()
    
    transform.fig = fig
    transform.ax1 = ax1
    transform.ax2 = ax2
    
    return fig


def update_plot(transform: CoordinateTransform):
    """更新绘图（保留当前窗口）"""
    if transform.fig is not None:
        plt.close(transform.fig)
    return create_plot(transform)


if __name__ == "__main__":
    transform = CoordinateTransform()
    transform.set_radar_position(0, 0.69118, -0.46487)
    transform.set_imu_position(-0.4163, -0.1525, -0.666)
    transform.set_target(0, 2, 1)
    create_plot(transform, single_plot=False)
    plt.show()
