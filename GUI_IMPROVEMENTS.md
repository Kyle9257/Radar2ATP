# GD2ATP GUI 完整功能说明

## 📋 功能概览

### 基础功能
1. **3D坐标变换可视化** - 雷达、ATP、IMU三坐标系的空间关系
2. **交互式参数调节** - 实时调整变换参数并观察效果
3. **自动保存/加载** - 参数自动保存到JSON，下次启动自动恢复

### 新增功能 ✨

#### 1. **JSON配置持久化** ✓

**功能说明**:
- 程序启动时自动从 `gd2atp_config.json` 加载上次保存的参数
- 每次参数修改后自动保存到JSON文件
- 支持手动保存/加载配置文件

**配置文件位置**: `gd2atp_config.json`（与程序同一目录）

**JSON文件结构**:
```json
{
    "radar_translation": [0.0, 0.69118, -0.46487],
    "radar_rotation_deg": [5.73, 2.86, 4.58],
    "imu_translation": [-0.4163, -0.1525, -0.666],
    "imu_rotation_deg": [0.0, 0.0, 0.0],
    "target_radar": [0, 2, 1],
    "radar_size": {"length": 0.3, "width": 0.3, "height": 0.3},
    "imu_size": {"length": 0.25, "width": 0.25, "height": 0.25},
    "atp_size": {"length": 0.4, "width": 0.4, "height": 0.4}
}
```

**使用方式**:
- **自动保存**: 修改参数并触发更新时自动保存
- **手动保存**: 点击 "Save Config" 按钮
- **手动加载**: 点击 "Load Config" 按钮
- **启动时**: 自动检测并加载 `gd2atp_config.json`（如果存在）

#### 2. **设备尺寸自定义** ✓

**功能说明**:
- 可以分别为ATP、IMU、Radar设置长、宽、高尺寸
- 3D图中设备立方体的大小会根据设置的值实时变化
- 尺寸单位为米（m）

**界面位置**: 左侧面板中，每个设备的第一个输入区域

**参数说明**:
| 设备 | 参数 | 默认值 | 说明 |
|------|------|--------|------|
| ATP | Length | 0.4m | ATP设备长度 |
| ATP | Width | 0.4m | ATP设备宽度 |
| ATP | Height | 0.4m | ATP设备高度 |
| IMU | Length | 0.25m | IMU设备长度 |
| IMU | Width | 0.25m | IMU设备宽度 |
| IMU | Height | 0.25m | IMU设备高度 |
| Radar | Length | 0.3m | Radar设备长度 |
| Radar | Width | 0.3m | Radar设备宽度 |
| Radar | Height | 0.3m | Radar设备高度 |

---

## 🎛️ 完整功能列表

### 参数控制

| 功能 | 位置 | 说明 |
|------|------|------|
| **ATP尺寸** | 左侧面板最上方 | 设置ATP设备的长、宽、高 |
| **IMU位移** | IMU to ATP Transform | IMU相对ATP的位置偏移 |
| **IMU旋转** | IMU to ATP Transform | IMU相对ATP的姿态角 |
| **IMU尺寸** | IMU参数下方 | 设置IMU设备的长、宽、高 |
| **Radar位移** | Radar to ATP Transform (r2o) | Radar相对ATP的位置偏移 |
| **Radar旋转** | Radar to ATP Transform (r2o) | Radar相对ATP的姿态角 |
| **Radar尺寸** | Radar参数下方 | 设置Radar设备的长、宽、高 |
| **目标位置** | Target Position (Radar Coord) | 目标在雷达坐标系中的位置 |
| **3D轴范围** | 3D Axis Range Control | X/Y/Z轴的显示范围 |
| **自动更新** | Auto Update on Change | 勾选后输入自动触发更新 |

### 操作按钮

| 按钮 | 功能 |
|------|------|
| **Update Plot** | 强制更新绘图（同时保存配置） |
| **Reset to Default** | 重置所有参数为默认值 |
| **Reset View** | 重置3D视图到默认角度 |
| **Save Config** | 手动保存当前配置到JSON |
| **Load Config** | 从JSON文件加载配置 |
| **Quit** | 退出程序 |

---

## 🚀 运行方式

```bash
cd "c:\Users\hengw\Desktop\GD2ATP"
python GD2ATP_gui.py
```

---

## 📁 文件清单

### 核心文件

| 文件 | 说明 |
|------|------|
| **GD2ATP.py** | 主入口（命令行模式） |
| **GD2ATP_core.py** | 核心模块（坐标变换 + 绘图） |
| **GD2ATP_gui.py** | GUI界面（交互控制） |
| **gd2atp_config.json** | 自动生成的配置文件 |

### 测试文件

| 文件 | 说明 |
|------|------|
| **test_gui.py** | GUI基础功能测试 |
| **test_new_features.py** | JSON和尺寸功能测试 |

---

## 🔧 核心API (GD2ATP_core.py)

### CoordinateTransform 类

#### 尺寸相关方法

```python
# 设置设备尺寸
transform.set_atp_size(length, width, height)
transform.set_imu_size(length, width, height)
transform.set_radar_size(length, width, height)

# 访问尺寸
print(transform.atp_size)    # {'length': 0.4, 'width': 0.4, 'height': 0.4}
print(transform.imu_size)    # {'length': 0.25, 'width': 0.25, 'height': 0.25}
print(transform.radar_size)  # {'length': 0.3, 'width': 0.3, 'height': 0.3}
```

#### JSON相关方法

```python
# 保存到JSON文件
transform.save_to_json('config.json')

# 从JSON文件加载
success = transform.load_from_json('config.json')

# 转换为字典
data = transform.to_dict()

# 从字典加载
transform.from_dict(data)
```

#### 坐标变换方法

```python
# 设置变换参数
transform.set_radar_position(x, y, z)      # 雷达到ATP位移
transform.set_radar_rotation(rx, ry, rz)  # 雷达旋转角（弧度）
transform.set_imu_position(x, y, z)        # IMU到ATP位移
transform.set_imu_rotation(rx, ry, rz)    # IMU旋转角（弧度）
transform.set_target(x, y, z)              # 目标在雷达坐标系中的位置

# 获取变换结果
target_in_atp = transform.get_target_in_atp()  # 目标在ATP坐标系中的位置
```

### create_plot 函数

```python
def create_plot(transform: CoordinateTransform, 
                figsize=(18, 10),          # 图形大小
                axis_ranges=None,          # 坐标轴范围
                view_angle=None,           # 视角角度
                single_plot=True):         # True=仅3D图, False=左右双图
    """
    创建3D绘图
    
    Parameters:
        transform: CoordinateTransform对象
        figsize: 图形大小元组 (宽, 高)
        axis_ranges: 坐标轴范围字典
            {'x': (min, max), 'y': (min, max), 'z': (min, max)}
        view_angle: 视角字典
            {'elev': elevation角度, 'azim': azimuth角度}
        single_plot: 是否使用单图模式
    
    Returns:
        fig: matplotlib Figure对象
    """
```

---

## 💡 使用技巧

### 1. 快速调整设备尺寸

在左侧面板的ATP Size / IMU Size / Radar Size区域：
- 直接修改L/W/H的值
- 按Enter或点击其他地方触发更新
- 3D图中的对应设备会立即更新大小

### 2. 保存当前配置

每次点击"Update Plot"时，配置会自动保存到 `gd2atp_config.json`。

如果想保存当前状态但不想更新绘图：
- 点击"Save Config"按钮

### 3. 恢复误修改

如果不小心改错了参数：
- 点击"Reset to Default"恢复所有默认值
- 或点击"Load Config"从JSON重新加载上次保存的状态

### 4. 固定视角进行对比

1. 调整3D视图到满意的角度
2. 修改参数观察变化
3. 视角会被保持，方便对比不同参数下的效果
4. 如需重置视角，点击"Reset View"

### 5. 自定义显示范围

使用"3D Axis Range Control"设置坐标轴范围：
- 适合观察局部细节
- 或查看大范围场景
- 范围值会在修改后自动应用

---

## 🧪 测试验证

### 运行所有测试

```bash
cd "c:\Users\hengw\Desktop\GD2ATP"
python test_new_features.py
```

### 测试覆盖的功能

✅ **JSON保存/加载**:
- 参数序列化和反序列化
- 数据一致性验证
- 文件读写操作

✅ **设备尺寸功能**:
- 尺寸参数设置和获取
- 3D绘图使用自定义尺寸
- JSON中尺寸数据的保存和加载

✅ **坐标变换**:
- 雷达坐标系到ATP坐标系的变换
- IMU坐标系到ATP坐标系的变换
- 目标位置在不同坐标系中的表示

---

## 🔍 示例：自定义设备尺寸

```python
from GD2ATP_core import CoordinateTransform, create_plot

# 创建变换对象
transform = CoordinateTransform()

# 设置参数
transform.set_radar_position(0, 0.5, -0.3)
transform.set_imu_position(-0.4, -0.2, -0.5)
transform.set_target(1, 3, 2)

# 设置自定义尺寸（假设实际设备尺寸）
transform.set_atp_size(0.6, 0.8, 0.5)    # ATP: 60cm x 80cm x 50cm
transform.set_imu_size(0.1, 0.1, 0.05)  # IMU: 10cm x 10cm x 5cm
transform.set_radar_size(0.5, 0.5, 0.3) # Radar: 50cm x 50cm x 30cm

# 保存配置
transform.save_to_json('my_config.json')

# 创建绘图
fig = create_plot(transform, figsize=(12, 8), single_plot=True)
```

---

## ⚠️ 注意事项

1. **JSON文件编码**: 使用UTF-8编码，支持中文路径
2. **尺寸单位**: 所有尺寸单位为米（m）
3. **角度单位**: 
   - GUI界面输入：度（°）
   - 内部计算：弧度
4. **坐标系统**: 
   - ATP坐标系为世界坐标系原点
   - 雷达和IMU的位置是相对于ATP的偏移
   - 目标位置是在雷达坐标系中的表示

---

## 📞 支持的功能请求

如果需要更多功能，可以考虑：

1. **多配置文件**: 支持保存/加载多个命名配置文件
2. **导出图片**: 将当前3D视图导出为PNG/JPG图片
3. **动画演示**: 展示参数连续变化的效果
4. **批量计算**: 输入多个目标位置，批量计算变换结果
5. **数据表格**: 显示更多详细的计算结果
6. **多语言界面**: 支持英文/中文界面切换

---

所有功能已测试通过 ✓
最后更新: 2026-04-08
