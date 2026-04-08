"""
GD2ATP GUI Module
交互界面模块 - 提供参数输入和实时可视化功能
"""
import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from GD2ATP_core import CoordinateTransform, create_plot


class GD2ATP_GUI:
    """GD2ATP交互界面类"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("GD2ATP Coordinate Transform Visualization")
        self.root.geometry("1600x1000")
        
        # JSON配置文件路径
        self.config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gd2atp_config.json')
        
        self.transform = CoordinateTransform()
        
        # 尝试从JSON文件加载配置
        loaded = self.transform.load_from_json(self.config_file)
        if loaded:
            print(f"已从 {self.config_file} 加载配置")
        
        # Plot相关变量
        self.plot_frame = None
        self.fig = None
        self.fig_canvas = None
        self.toolbar = None
        self.current_view_angle = {'elev': 25, 'azim': 45}
        
        # 输入验证状态
        self._auto_update_enabled = True
        self._loading_params = False  # 防止加载时触发更新
        self._update_scheduled = None  # 用于防抖
        
        self.create_widgets()
        self.update_plot()
    
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧控制面板（较窄）
        control_frame = ttk.LabelFrame(main_frame, text="Parameter Input", padding=10)
        control_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10), ipadx=5)
        
        # 右侧绘图区域（占据大部分空间）
        self.plot_frame = ttk.Frame(main_frame)
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.create_control_panel(control_frame)
    
    def _create_size_matrix(self, parent):
        """创建设备尺寸矩阵
        
        布局:
        |        | Vehicle | Device | ATP | IMU  | Radar |
        |--------|---------|--------|-----|------|-------|
        | L:     | [input] | [inp]  |[inp]| [inp]| [inp] |
        | W:     | [input] | [inp]  |[inp]| [inp]| [inp] |
        | H:     | [input] | [inp]  |[inp]| [inp]| [inp] |
        """
        font_size = 12
        
        self.vehicle_l_var = tk.StringVar(value=str(self.transform.vehicle_size.get('length', 4.0)))
        self.vehicle_w_var = tk.StringVar(value=str(self.transform.vehicle_size.get('width', 2.0)))
        self.vehicle_h_var = tk.StringVar(value=str(self.transform.vehicle_size.get('height', 0.6)))
        self.device_l_var = tk.StringVar(value=str(self.transform.device_size.get('length', 0.6)))
        self.device_w_var = tk.StringVar(value=str(self.transform.device_size.get('width', 0.6)))
        self.device_h_var = tk.StringVar(value=str(self.transform.device_size.get('height', 0.8)))
        self.atp_l_var = tk.StringVar(value=str(self.transform.atp_size.get('length', 0.4)))
        self.atp_w_var = tk.StringVar(value=str(self.transform.atp_size.get('width', 0.4)))
        self.atp_h_var = tk.StringVar(value=str(self.transform.atp_size.get('height', 0.4)))
        self.imu_l_var = tk.StringVar(value=str(self.transform.imu_size.get('length', 0.25)))
        self.imu_w_var = tk.StringVar(value=str(self.transform.imu_size.get('width', 0.25)))
        self.imu_h_var = tk.StringVar(value=str(self.transform.imu_size.get('height', 0.25)))
        self.radar_l_var = tk.StringVar(value=str(self.transform.radar_size.get('length', 0.3)))
        self.radar_w_var = tk.StringVar(value=str(self.transform.radar_size.get('width', 0.3)))
        self.radar_h_var = tk.StringVar(value=str(self.transform.radar_size.get('height', 0.3)))
        
        var_map = {
            'vehicle': {'L': self.vehicle_l_var, 'W': self.vehicle_w_var, 'H': self.vehicle_h_var},
            'device': {'L': self.device_l_var, 'W': self.device_w_var, 'H': self.device_h_var},
            'atp': {'L': self.atp_l_var, 'W': self.atp_w_var, 'H': self.atp_h_var},
            'imu': {'L': self.imu_l_var, 'W': self.imu_w_var, 'H': self.imu_h_var},
            'radar': {'L': self.radar_l_var, 'W': self.radar_w_var, 'H': self.radar_h_var},
        }
        
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill=tk.X)
        
        ttk.Label(header_frame, text="", width=5, font=('Arial', font_size, 'bold')).pack(side=tk.LEFT, padx=1)
        for device in ['Vehicle', 'Device', 'ATP', 'IMU', 'Radar']:
            ttk.Label(header_frame, text=device, width=7, font=('Arial', font_size, 'bold')).pack(side=tk.LEFT, padx=1)
        
        for dim in ['L:', 'W:', 'H:']:
            row_frame = ttk.Frame(parent)
            row_frame.pack(fill=tk.X, pady=1)
            ttk.Label(row_frame, text=dim, width=5, font=('Arial', font_size, 'bold')).pack(side=tk.LEFT, padx=1)
            
            for device_key in ['vehicle', 'device', 'atp', 'imu', 'radar']:
                var = var_map[device_key][dim[0]]
                entry = ttk.Entry(row_frame, textvariable=var, width=7, font=('Arial', font_size))
                entry.pack(side=tk.LEFT, padx=1)
                entry.bind('<FocusOut>', lambda e, k=device_key: self._on_size_changed(k))
                entry.bind('<Return>', lambda e, k=device_key: self._on_size_changed(k))
    
    def _create_size_input_row(self, parent, label, size_dict, device_key):
        """创建设备尺寸输入行
        
        Args:
            parent: 父容器
            label: 标签文本
            size_dict: 尺寸字典引用
            device_key: 设备键名 ('atp', 'imu', 'radar')
        """
        frame = ttk.LabelFrame(parent, text=f"{label} Size (m)", padding=5)
        frame.pack(fill=tk.X, pady=(0, 5))
        
        if device_key == 'vehicle':
            self.vehicle_l_var = tk.StringVar(value=str(size_dict.get('length', 4.0)))
            self.vehicle_w_var = tk.StringVar(value=str(size_dict.get('width', 2.0)))
            self.vehicle_h_var = tk.StringVar(value=str(size_dict.get('height', 0.6)))
            vars_list = [("L:", self.vehicle_l_var), ("W:", self.vehicle_w_var), ("H:", self.vehicle_h_var)]
        elif device_key == 'atp':
            self.atp_l_var = tk.StringVar(value=str(size_dict.get('length', 0.4)))
            self.atp_w_var = tk.StringVar(value=str(size_dict.get('width', 0.4)))
            self.atp_h_var = tk.StringVar(value=str(size_dict.get('height', 0.4)))
            vars_list = [("L:", self.atp_l_var), ("W:", self.atp_w_var), ("H:", self.atp_h_var)]
        elif device_key == 'imu':
            self.imu_l_var = tk.StringVar(value=str(size_dict.get('length', 0.25)))
            self.imu_w_var = tk.StringVar(value=str(size_dict.get('width', 0.25)))
            self.imu_h_var = tk.StringVar(value=str(size_dict.get('height', 0.25)))
            vars_list = [("L:", self.imu_l_var), ("W:", self.imu_w_var), ("H:", self.imu_h_var)]
        else:  # radar
            self.radar_l_var = tk.StringVar(value=str(size_dict.get('length', 0.3)))
            self.radar_w_var = tk.StringVar(value=str(size_dict.get('width', 0.3)))
            self.radar_h_var = tk.StringVar(value=str(size_dict.get('height', 0.3)))
            vars_list = [("L:", self.radar_l_var), ("W:", self.radar_w_var), ("H:", self.radar_h_var)]
        
        for lbl, var in vars_list:
            row_frame = ttk.Frame(frame)
            row_frame.pack(fill=tk.X, pady=1)
            ttk.Label(row_frame, text=f"{lbl}", width=4).pack(side=tk.LEFT)
            entry = ttk.Entry(row_frame, textvariable=var, width=10)
            entry.pack(side=tk.LEFT, padx=2)
            entry.bind('<FocusOut>', lambda e, k=device_key: self._on_size_changed(k))
            entry.bind('<Return>', lambda e, k=device_key: self._on_size_changed(k))
    
    def _on_size_changed(self, device_key):
        """尺寸改变回调"""
        if self._loading_params:
            return
        try:
            if device_key == 'vehicle':
                l = float(self.vehicle_l_var.get())
                w = float(self.vehicle_w_var.get())
                h = float(self.vehicle_h_var.get())
                self.transform.set_vehicle_size(l, w, h)
            elif device_key == 'device':
                l = float(self.device_l_var.get())
                w = float(self.device_w_var.get())
                h = float(self.device_h_var.get())
                self.transform.set_device_size(l, w, h)
            elif device_key == 'atp':
                l = float(self.atp_l_var.get())
                w = float(self.atp_w_var.get())
                h = float(self.atp_h_var.get())
                self.transform.set_atp_size(l, w, h)
            elif device_key == 'imu':
                l = float(self.imu_l_var.get())
                w = float(self.imu_w_var.get())
                h = float(self.imu_h_var.get())
                self.transform.set_imu_size(l, w, h)
            else:  # radar
                l = float(self.radar_l_var.get())
                w = float(self.radar_w_var.get())
                h = float(self.radar_h_var.get())
                self.transform.set_radar_size(l, w, h)
            
            if self.auto_update_var.get():
                self._schedule_update()
        except ValueError:
            pass
    
    def _schedule_update(self):
        """防抖更新"""
        if self._update_scheduled is not None:
            self.root.after_cancel(self._update_scheduled)
        self._update_scheduled = self.root.after(150, self._do_update)
    
    def _do_update(self):
        """执行更新"""
        self._update_scheduled = None
        self._update_plot_with_params()
        self._save_config()
    
    def _on_vehicle_changed(self):
        """车辆坐标改变回调"""
        if self._loading_params:
            return
        try:
            x = float(self.vehicle_x_var.get())
            y = float(self.vehicle_y_var.get())
            z = float(self.vehicle_z_var.get())
            
            rx = float(self.vehicle_rx_var.get()) * np.pi / 180
            ry = float(self.vehicle_ry_var.get()) * np.pi / 180
            rz = float(self.vehicle_rz_var.get()) * np.pi / 180
            
            self.transform.set_vehicle_position(x, y, z)
            self.transform.set_vehicle_rotation(rx, ry, rz)
            
            if self.auto_update_var.get():
                self._schedule_update()
        except ValueError:
            pass
    
    def create_control_panel(self, parent):
        """创建控制面板 - 重组布局"""
        font_size = 12
        label_font = ('Arial', font_size, 'bold')
        entry_font = ('Arial', font_size)
        
        # ============ 物体尺寸区域 (2x2矩阵) ============
        size_frame = ttk.LabelFrame(parent, text="Object Sizes", padding=8)
        size_frame.pack(fill=tk.X, pady=(0, 5))
        
        self._create_size_matrix(size_frame)
        
        # ============ 车辆坐标控制 ============
        vehicle_coord_frame = ttk.LabelFrame(parent, text="Vehicle Coordinate", padding=8)
        vehicle_coord_frame.pack(fill=tk.X, pady=(0, 5))
        
        trans_rot_frame = ttk.Frame(vehicle_coord_frame)
        trans_rot_frame.pack(fill=tk.X)
        
        left_frame = ttk.Frame(trans_rot_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        right_frame = ttk.Frame(trans_rot_frame)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        ttk.Label(left_frame, text="Translation (m):", font=label_font).pack(anchor=tk.W)
        
        self.vehicle_x_var = tk.StringVar(value="0.0")
        self.vehicle_y_var = tk.StringVar(value="0.0")
        self.vehicle_z_var = tk.StringVar(value="0.0")
        
        for label_text, var in [("X:", self.vehicle_x_var), ("Y:", self.vehicle_y_var), ("Z:", self.vehicle_z_var)]:
            row_frame = ttk.Frame(left_frame)
            row_frame.pack(fill=tk.X, pady=1)
            ttk.Label(row_frame, text=f"  {label_text}", width=6, font=label_font).pack(side=tk.LEFT)
            entry = ttk.Entry(row_frame, textvariable=var, width=10, font=entry_font)
            entry.pack(side=tk.LEFT, padx=2)
            entry.bind('<FocusOut>', lambda e: self._on_vehicle_changed())
            entry.bind('<Return>', lambda e: self._on_vehicle_changed())
        
        ttk.Label(right_frame, text="Rotation (deg):", font=label_font).pack(anchor=tk.W)
        
        self.vehicle_rx_var = tk.StringVar(value="0.0")
        self.vehicle_ry_var = tk.StringVar(value="0.0")
        self.vehicle_rz_var = tk.StringVar(value="0.0")
        
        for label_text, var in [("Pitch (X):", self.vehicle_rx_var), ("Roll (Y):", self.vehicle_ry_var), ("Yaw (Z):", self.vehicle_rz_var)]:
            row_frame = ttk.Frame(right_frame)
            row_frame.pack(fill=tk.X, pady=1)
            ttk.Label(row_frame, text=f"  {label_text}", width=10, font=label_font).pack(side=tk.LEFT)
            entry = ttk.Entry(row_frame, textvariable=var, width=10, font=entry_font)
            entry.pack(side=tk.LEFT, padx=2)
            entry.bind('<FocusOut>', lambda e: self._on_vehicle_changed())
            entry.bind('<Return>', lambda e: self._on_vehicle_changed())
        
        # ============ IMU参数 ============
        imu_frame = ttk.LabelFrame(parent, text="IMU to ATP Transform", padding=8)
        imu_frame.pack(fill=tk.X, pady=(0, 5))
        
        trans_rot_frame = ttk.Frame(imu_frame)
        trans_rot_frame.pack(fill=tk.X)
        
        left_frame = ttk.Frame(trans_rot_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        right_frame = ttk.Frame(trans_rot_frame)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        ttk.Label(left_frame, text="Translation (m):", font=label_font).pack(anchor=tk.W)
        
        self.imu_x_var = tk.StringVar(value=str(self.transform.imu_pos[0]))
        self.imu_y_var = tk.StringVar(value=str(self.transform.imu_pos[1]))
        self.imu_z_var = tk.StringVar(value=str(self.transform.imu_pos[2]))
        
        for label_text, var in [("X:", self.imu_x_var), ("Y:", self.imu_y_var), ("Z:", self.imu_z_var)]:
            row_frame = ttk.Frame(left_frame)
            row_frame.pack(fill=tk.X, pady=1)
            ttk.Label(row_frame, text=f"  {label_text}", width=6, font=label_font).pack(side=tk.LEFT)
            entry = ttk.Entry(row_frame, textvariable=var, width=10, font=entry_font)
            entry.pack(side=tk.LEFT, padx=2)
            entry.bind('<FocusOut>', lambda e, v=var: self._validate_and_update(v))
            entry.bind('<Return>', lambda e: self.on_update())
        
        ttk.Label(right_frame, text="Rotation (deg):", font=label_font).pack(anchor=tk.W)
        
        self.imu_rx_var = tk.StringVar(value=str(np.degrees(self.transform.r2i_rx)))
        self.imu_ry_var = tk.StringVar(value=str(np.degrees(self.transform.r2i_ry)))
        self.imu_rz_var = tk.StringVar(value=str(np.degrees(self.transform.r2i_rz)))
        
        for label_text, var in [("Pitch (X):", self.imu_rx_var), ("Roll (Y):", self.imu_ry_var), ("Yaw (Z):", self.imu_rz_var)]:
            row_frame = ttk.Frame(right_frame)
            row_frame.pack(fill=tk.X, pady=1)
            ttk.Label(row_frame, text=f"  {label_text}", width=10, font=label_font).pack(side=tk.LEFT)
            entry = ttk.Entry(row_frame, textvariable=var, width=10, font=entry_font)
            entry.pack(side=tk.LEFT, padx=2)
            entry.bind('<FocusOut>', lambda e, v=var: self._validate_and_update(v))
            entry.bind('<Return>', lambda e: self.on_update())
        
        # ============ 雷达参数 ============
        radar_frame = ttk.LabelFrame(parent, text="Radar to ATP Transform (r2o)", padding=8)
        radar_frame.pack(fill=tk.X, pady=(0, 5))
        
        trans_rot_frame = ttk.Frame(radar_frame)
        trans_rot_frame.pack(fill=tk.X)
        
        left_frame = ttk.Frame(trans_rot_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        right_frame = ttk.Frame(trans_rot_frame)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        ttk.Label(left_frame, text="Translation (m):", font=label_font).pack(anchor=tk.W)
        
        self.radar_x_var = tk.StringVar(value=str(self.transform.radar_pos[0]))
        self.radar_y_var = tk.StringVar(value=str(self.transform.radar_pos[1]))
        self.radar_z_var = tk.StringVar(value=str(self.transform.radar_pos[2]))
        
        for label_text, var in [("X:", self.radar_x_var), ("Y:", self.radar_y_var), ("Z:", self.radar_z_var)]:
            row_frame = ttk.Frame(left_frame)
            row_frame.pack(fill=tk.X, pady=1)
            ttk.Label(row_frame, text=f"  {label_text}", width=6, font=label_font).pack(side=tk.LEFT)
            entry = ttk.Entry(row_frame, textvariable=var, width=10, font=entry_font)
            entry.pack(side=tk.LEFT, padx=2)
            entry.bind('<FocusOut>', lambda e, v=var: self._validate_and_update(v))
            entry.bind('<Return>', lambda e: self.on_update())
        
        ttk.Label(right_frame, text="Rotation (deg):", font=label_font).pack(anchor=tk.W)
        
        self.radar_rx_var = tk.StringVar(value=str(np.degrees(self.transform.r2o_rx)))
        self.radar_ry_var = tk.StringVar(value=str(np.degrees(self.transform.r2o_ry)))
        self.radar_rz_var = tk.StringVar(value=str(np.degrees(self.transform.r2o_rz)))
        
        for label_text, var in [("Pitch (X):", self.radar_rx_var), ("Roll (Y):", self.radar_ry_var), ("Yaw (Z):", self.radar_rz_var)]:
            row_frame = ttk.Frame(right_frame)
            row_frame.pack(fill=tk.X, pady=1)
            ttk.Label(row_frame, text=f"  {label_text}", width=10, font=label_font).pack(side=tk.LEFT)
            entry = ttk.Entry(row_frame, textvariable=var, width=10, font=entry_font)
            entry.pack(side=tk.LEFT, padx=2)
            entry.bind('<FocusOut>', lambda e, v=var: self._validate_and_update(v))
            entry.bind('<Return>', lambda e: self.on_update())
        
        # ============ 目标参数 ============
        target_frame = ttk.LabelFrame(parent, text="Target Position (Radar Coord)", padding=8)
        target_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.target_x_var = tk.StringVar(value=str(self.transform.target_in_radar[0]))
        self.target_y_var = tk.StringVar(value=str(self.transform.target_in_radar[1]))
        self.target_z_var = tk.StringVar(value=str(self.transform.target_in_radar[2]))
        
        for label_text, var in [("X (m):", self.target_x_var), ("Y (m):", self.target_y_var), ("Z (m):", self.target_z_var)]:
            row_frame = ttk.Frame(target_frame)
            row_frame.pack(fill=tk.X, pady=1)
            ttk.Label(row_frame, text=f"  {label_text}", width=8, font=label_font).pack(side=tk.LEFT)
            entry = ttk.Entry(row_frame, textvariable=var, width=10, font=entry_font)
            entry.pack(side=tk.LEFT, padx=2)
            entry.bind('<FocusOut>', lambda e, v=var: self._validate_and_update(v))
            entry.bind('<Return>', lambda e: self.on_update())
        
        # 3D图坐标轴范围控制
        axis_frame = ttk.LabelFrame(parent, text="3D Axis Range Control", padding=8)
        axis_frame.pack(fill=tk.X, pady=(0, 5))
        
        # 初始化坐标轴范围变量
        self.axis_x_min_var = tk.StringVar(value="-5.0")
        self.axis_x_max_var = tk.StringVar(value="5.0")
        self.axis_y_min_var = tk.StringVar(value="-5.0")
        self.axis_y_max_var = tk.StringVar(value="5.0")
        self.axis_z_min_var = tk.StringVar(value="-3.0")
        self.axis_z_max_var = tk.StringVar(value="5.0")
        
        axis_vars = [
            ("X", self.axis_x_min_var, self.axis_x_max_var),
            ("Y", self.axis_y_min_var, self.axis_y_max_var),
            ("Z", self.axis_z_min_var, self.axis_z_max_var)
        ]
        
        for axis_name, min_var, max_var in axis_vars:
            ttk.Label(axis_frame, text=f"{axis_name} Range:", font=label_font).pack(anchor=tk.W)
            range_frame = ttk.Frame(axis_frame)
            range_frame.pack(fill=tk.X, pady=2)
            ttk.Label(range_frame, text="Min:", font=label_font).pack(side=tk.LEFT)
            min_entry = ttk.Entry(range_frame, textvariable=min_var, width=8, font=entry_font)
            min_entry.pack(side=tk.LEFT, padx=2)
            min_entry.bind('<FocusOut>', lambda e: self._update_axis_range())
            min_entry.bind('<Return>', lambda e: self._update_axis_range())
            ttk.Label(range_frame, text="Max:", font=label_font).pack(side=tk.LEFT, padx=(10, 0))
            max_entry = ttk.Entry(range_frame, textvariable=max_var, width=8, font=entry_font)
            max_entry.pack(side=tk.LEFT, padx=2)
            max_entry.bind('<FocusOut>', lambda e: self._update_axis_range())
            max_entry.bind('<Return>', lambda e: self._update_axis_range())
        
        # 自动更新复选框
        auto_frame = ttk.Frame(parent)
        auto_frame.pack(fill=tk.X, pady=(0, 5))
        self.auto_update_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            auto_frame, 
            text="Auto Update on Change", 
            variable=self.auto_update_var
        ).pack(anchor=tk.W)
        
        # 按钮
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(button_frame, text="Update Plot", command=self.on_update).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Reset to Default", command=self.on_reset).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Reset View", command=self._reset_view_angle).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Save Config", command=self._save_config).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Load Config", command=self._load_config).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Quit", command=self.root.quit).pack(fill=tk.X, pady=2)
        
        # 状态栏
        status_frame = ttk.Frame(parent)
        status_frame.pack(fill=tk.X, pady=(5, 0), side=tk.BOTTOM)
        self.status_label = ttk.Label(status_frame, text="Ready", relief=tk.SUNKEN, anchor=tk.W, font=label_font)
        self.status_label.pack(fill=tk.X)
    
    def _validate_and_update(self, var):
        """验证输入并在自动更新模式下更新绘图"""
        try:
            float(var.get())
        except ValueError:
            pass
        
        if self.auto_update_var.get() and not self._loading_params:
            self.on_update()
    
    def _update_axis_range(self):
        """更新坐标轴范围"""
        if not self.auto_update_var.get():
            return
        
        try:
            x_min = float(self.axis_x_min_var.get())
            x_max = float(self.axis_x_max_var.get())
            y_min = float(self.axis_y_min_var.get())
            y_max = float(self.axis_y_max_var.get())
            z_min = float(self.axis_z_min_var.get())
            z_max = float(self.axis_z_max_var.get())
            
            if x_min >= x_max or y_min >= y_max or z_min >= z_max:
                self.status_label.config(text="Error: Min must be less than Max")
                return
            
            axis_ranges = {
                'x': (x_min, x_max),
                'y': (y_min, y_max),
                'z': (z_min, z_max)
            }
            
            self._update_plot_with_params(axis_ranges)
            
        except ValueError:
            self.status_label.config(text="Error: Invalid axis range values")
    
    def _reset_view_angle(self):
        """重置视角"""
        self.current_view_angle = {'elev': 25, 'azim': 45}
        self.on_update()
        self.status_label.config(text="View angle reset to default")
    
    def _save_config(self):
        """保存配置到JSON文件"""
        try:
            # 先获取当前界面参数
            self._update_transform_from_gui()
            # 保存到文件
            self.transform.save_to_json(self.config_file)
            self.status_label.config(text=f"配置已保存到 {os.path.basename(self.config_file)}")
        except Exception as e:
            messagebox.showerror("保存错误", f"保存配置失败:\n{str(e)}")
            self.status_label.config(text=f"Error: 保存失败 - {str(e)}")
    
    def _load_config(self):
        """从JSON文件加载配置"""
        try:
            if os.path.exists(self.config_file):
                self.transform.load_from_json(self.config_file)
                self._update_gui_from_transform()
                self.on_update()
                self.status_label.config(text=f"配置已从 {os.path.basename(self.config_file)} 加载")
            else:
                messagebox.showinfo("信息", f"配置文件不存在:\n{self.config_file}")
        except Exception as e:
            messagebox.showerror("加载错误", f"加载配置失败:\n{str(e)}")
            self.status_label.config(text=f"Error: 加载失败 - {str(e)}")
    
    def _update_transform_from_gui(self):
        """从GUI更新transform对象"""
        # 获取雷达参数
        radar_x = float(self.radar_x_var.get())
        radar_y = float(self.radar_y_var.get())
        radar_z = float(self.radar_z_var.get())
        
        radar_rx = float(self.radar_rx_var.get()) * np.pi / 180
        radar_ry = float(self.radar_ry_var.get()) * np.pi / 180
        radar_rz = float(self.radar_rz_var.get()) * np.pi / 180
        
        # 获取IMU参数
        imu_x = float(self.imu_x_var.get())
        imu_y = float(self.imu_y_var.get())
        imu_z = float(self.imu_z_var.get())
        
        imu_rx = float(self.imu_rx_var.get()) * np.pi / 180
        imu_ry = float(self.imu_ry_var.get()) * np.pi / 180
        imu_rz = float(self.imu_rz_var.get()) * np.pi / 180
        
        # 获取目标参数
        target_x = float(self.target_x_var.get())
        target_y = float(self.target_y_var.get())
        target_z = float(self.target_z_var.get())
        
        # 获取尺寸参数
        atp_l = float(self.atp_l_var.get())
        atp_w = float(self.atp_w_var.get())
        atp_h = float(self.atp_h_var.get())
        
        imu_l = float(self.imu_l_var.get())
        imu_w = float(self.imu_w_var.get())
        imu_h = float(self.imu_h_var.get())
        
        radar_l = float(self.radar_l_var.get())
        radar_w = float(self.radar_w_var.get())
        radar_h = float(self.radar_h_var.get())
        
        # 更新transform
        self.transform.set_radar_position(radar_x, radar_y, radar_z)
        self.transform.set_radar_rotation(radar_rx, radar_ry, radar_rz)
        self.transform.set_imu_position(imu_x, imu_y, imu_z)
        self.transform.set_imu_rotation(imu_rx, imu_ry, imu_rz)
        self.transform.set_target(target_x, target_y, target_z)
        self.transform.set_atp_size(atp_l, atp_w, atp_h)
        self.transform.set_imu_size(imu_l, imu_w, imu_h)
        self.transform.set_radar_size(radar_l, radar_w, radar_h)
    
    def _update_gui_from_transform(self):
        """更新GUI从transform对象"""
        self._loading_params = True
        
        # 更新雷达参数
        self.radar_x_var.set(str(self.transform.radar_pos[0]))
        self.radar_y_var.set(str(self.transform.radar_pos[1]))
        self.radar_z_var.set(str(self.transform.radar_pos[2]))
        self.radar_rx_var.set(str(np.degrees(self.transform.r2o_rx)))
        self.radar_ry_var.set(str(np.degrees(self.transform.r2o_ry)))
        self.radar_rz_var.set(str(np.degrees(self.transform.r2o_rz)))
        
        # 更新IMU参数
        self.imu_x_var.set(str(self.transform.imu_pos[0]))
        self.imu_y_var.set(str(self.transform.imu_pos[1]))
        self.imu_z_var.set(str(self.transform.imu_pos[2]))
        self.imu_rx_var.set(str(np.degrees(self.transform.r2i_rx)))
        self.imu_ry_var.set(str(np.degrees(self.transform.r2i_ry)))
        self.imu_rz_var.set(str(np.degrees(self.transform.r2i_rz)))
        
        # 更新目标参数
        self.target_x_var.set(str(self.transform.target_in_radar[0]))
        self.target_y_var.set(str(self.transform.target_in_radar[1]))
        self.target_z_var.set(str(self.transform.target_in_radar[2]))
        
        # 更新尺寸参数
        self.atp_l_var.set(str(self.transform.atp_size['length']))
        self.atp_w_var.set(str(self.transform.atp_size['width']))
        self.atp_h_var.set(str(self.transform.atp_size['height']))
        
        self.imu_l_var.set(str(self.transform.imu_size['length']))
        self.imu_w_var.set(str(self.transform.imu_size['width']))
        self.imu_h_var.set(str(self.transform.imu_size['height']))
        
        self.radar_l_var.set(str(self.transform.radar_size['length']))
        self.radar_w_var.set(str(self.transform.radar_size['width']))
        self.radar_h_var.set(str(self.transform.radar_size['height']))
        
        self._loading_params = False
    
    def on_update(self):
        """更新按钮回调"""
        try:
            self._save_current_view_angle()
            
            # 从GUI更新transform
            self._update_transform_from_gui()
            
            # 保存配置
            self._save_config()
            
            # 更新绘图
            self._update_plot_with_params()
            
            self.status_label.config(text="绘图已更新")
            
        except ValueError as e:
            messagebox.showerror("输入错误", "请输入有效的数值。")
            self.status_label.config(text="错误: 无效的输入值")
        except Exception as e:
            import traceback
            messagebox.showerror("错误", f"更新失败:\n{str(e)}\n\n{traceback.format_exc()}")
            self.status_label.config(text=f"错误: {str(e)}")
    
    def _save_current_view_angle(self):
        """保存当前视角"""
        if self.transform.ax1 is not None:
            self.current_view_angle['elev'] = self.transform.ax1.elev
            self.current_view_angle['azim'] = self.transform.ax1.azim
    
    def _update_plot_with_params(self, axis_ranges=None):
        """使用当前参数更新绘图"""
        try:
            # 保存当前视角
            if self.transform.ax1 is not None:
                try:
                    self.current_view_angle['elev'] = self.transform.ax1.elev
                    self.current_view_angle['azim'] = self.transform.ax1.azim
                except:
                    pass
            
            # 清理旧资源
            if self.fig_canvas is not None:
                try:
                    self.fig_canvas.get_tk_widget().destroy()
                except:
                    pass
                self.fig_canvas = None
            
            if self.toolbar is not None:
                try:
                    self.toolbar.destroy()
                except:
                    pass
                self.toolbar = None
            
            if self.fig is not None:
                try:
                    plt.close(self.fig)
                except:
                    pass
                self.fig = None
            
            # 获取坐标轴范围
            if axis_ranges is None:
                try:
                    x_min = float(self.axis_x_min_var.get())
                    x_max = float(self.axis_x_max_var.get())
                    y_min = float(self.axis_y_min_var.get())
                    y_max = float(self.axis_y_max_var.get())
                    z_min = float(self.axis_z_min_var.get())
                    z_max = float(self.axis_z_max_var.get())
                    
                    if x_min < x_max and y_min < y_max and z_min < z_max:
                        axis_ranges = {
                            'x': (x_min, x_max),
                            'y': (y_min, y_max),
                            'z': (z_min, z_max)
                        }
                except ValueError:
                    axis_ranges = None
            
            # 创建绘图 - 使用单图模式
            self.fig = create_plot(
                self.transform, 
                figsize=(14, 10),
                axis_ranges=axis_ranges,
                view_angle=self.current_view_angle,
                single_plot=True
            )
            
            self.fig_canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
            self.fig_canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
            
            self.toolbar = NavigationToolbar2Tk(self.fig_canvas, self.plot_frame)
            
            # 绑定画布点击事件以保存视角
            self.fig_canvas.mpl_connect('motion_notify_event', self._on_canvas_interact)
            self.fig_canvas.mpl_connect('button_release_event', self._on_canvas_interact)
            
            self.fig_canvas.draw()
            
        except Exception as e:
            import traceback
            print(f"绘图错误详情: {traceback.format_exc()}")
            messagebox.showerror("错误", f"更新绘图失败:\n{str(e)}\n\n{traceback.format_exc()}")
    
    def _on_canvas_interact(self, event):
        """画布交互回调 - 保存视角变化"""
        pass
    
    def update_plot(self):
        """更新绘图（兼容旧接口）"""
        self._update_plot_with_params()
    
    def on_reset(self):
        """重置按钮回调"""
        self._loading_params = True
        
        # 重置雷达参数
        self.radar_x_var.set("0.0")
        self.radar_y_var.set("0.69118")
        self.radar_z_var.set("-0.46487")
        self.radar_rx_var.set("0.0")
        self.radar_ry_var.set("0.0")
        self.radar_rz_var.set("0.0")
        
        # 重置IMU参数
        self.imu_x_var.set("-0.4163")
        self.imu_y_var.set("-0.1525")
        self.imu_z_var.set("-0.666")
        self.imu_rx_var.set("0.0")
        self.imu_ry_var.set("0.0")
        self.imu_rz_var.set("0.0")
        
        # 重置目标参数
        self.target_x_var.set("0.0")
        self.target_y_var.set("2.0")
        self.target_z_var.set("1.0")
        
        # 重置ATP尺寸
        self.atp_l_var.set("0.4")
        self.atp_w_var.set("0.4")
        self.atp_h_var.set("0.4")
        
        # 重置IMU尺寸
        self.imu_l_var.set("0.25")
        self.imu_w_var.set("0.25")
        self.imu_h_var.set("0.25")
        
        # 重置雷达尺寸
        self.radar_l_var.set("0.3")
        self.radar_w_var.set("0.3")
        self.radar_h_var.set("0.3")
        
        # 重置坐标轴范围
        self.axis_x_min_var.set("-5.0")
        self.axis_x_max_var.set("5.0")
        self.axis_y_min_var.set("-5.0")
        self.axis_y_max_var.set("5.0")
        self.axis_z_min_var.set("-3.0")
        self.axis_z_max_var.set("5.0")
        
        # 重置视角
        self.current_view_angle = {'elev': 25, 'azim': 45}
        
        self._loading_params = False
        
        self._update_transform_from_gui()
        self._save_config()
        self.on_update()
        self.status_label.config(text="参数已重置为默认值")


def main():
    """主函数"""
    root = tk.Tk()
    app = GD2ATP_GUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
