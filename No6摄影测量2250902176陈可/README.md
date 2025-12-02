# ROS Bag 点云数据解析与可视化工具

这是一个用于解析 ROS Bag 文件中的点云数据并进行可视化的完整解决方案。

## 🚀 功能特点

### 数据提取
- ✅ 从 ROS Bag 文件中提取点云数据
- ✅ 支持多种数据格式输出（CSV、TXT）
- ✅ 自动数据统计和分析
- ✅ 支持大规模点云数据处理（测试通过：83,213 个点）

### 可视化生成
- ✅ 俯视图（XY平面）
- ✅ 高度图（Z值颜色编码）
- ✅ 3D投影视图
- ✅ 高质量 PNG 格式输出（500×500 像素）
- ✅ 数据采样优化，确保可视化效果

### 项目管理
- ✅ 自动化文件组织和管理
- ✅ 统一的输出目录结构
- ✅ 清晰的项目结构

## 📋 快速开始

### 安装依赖

```bash
# 安装必要的 Python 库
pip install numpy pillow
```

### 提取点云数据

```bash
# 运行点云提取工具
python bag_dump_tool.py
```

工具会自动：
- 读取 `rotation.bag` 文件
- 提取点云数据
- 保存到 `output/bag_extraction_results/` 目录
- 生成数据统计报告

### 生成可视化

```bash
# 运行 PNG 可视化生成工具
python create_pointcloud_png.py
```

工具会自动：
- 加载提取的点云数据
- 生成三种不同视角的可视化
- 保存为 PNG 图片到 `output/` 目录

## 🔧 核心工具说明

### 1. 点云提取工具 (`bag_dump_tool.py`)

**功能**：从 ROS Bag 文件中提取点云数据

**特点**：
- 直接二进制数据提取，不依赖 ROS 环境
- 自动识别点云数据结构
- 支持大规模数据处理
- 生成详细的统计信息

**输出**：
- `output/bag_extraction_results/pointcloud_YYYYMMDD_HHMMSS.csv`
- `output/bag_extraction_results/pointcloud_YYYYMMDD_HHMMSS.txt`
- `output/bag_extraction_results/statistics_YYYYMMDD_HHMMSS.txt`

### 2. PNG 可视化生成器 (`create_pointcloud_png.py`)

**功能**：将点云数据转换为高质量的 PNG 可视化图片

**生成的视图**：
- **俯视图**：显示点云在 XY 平面的分布
- **高度图**：使用颜色编码表示 Z 轴高度
- **3D投影**：提供点云的立体视觉效果

**图片规格**：
- 尺寸：500×500 像素
- 格式：PNG
- 分辨率：高质量，清晰显示点云特征

### 3. 极简可视化工具 (`ultra_simple_visual.py`)

**功能**：备用的点云可视化工具

**特点**：
- 轻量级实现，占用资源少
- 支持多种输出格式
- 适合简单的可视化需求

### 4. 文件管理工具 (`organize_outputs.py`)

**功能**：管理和组织项目输出文件

**特点**：
- 自动创建和维护输出目录结构
- 支持文件格式转换
- 提供详细的文件统计信息

## 📁 项目结构

```
├── bag_dump_tool.py          # 点云提取主工具
├── create_pointcloud_png.py  # PNG可视化生成器
├── ultra_simple_visual.py    # 备用可视化工具
├── organize_outputs.py       # 文件管理工具
├── rotation.bag              # ROS Bag 数据文件
└── output/                   # 输出目录
    ├── pointcloud_topview_YYYYMMDD_HHMMSS.png      # 俯视图
    ├── pointcloud_heightmap_YYYYMMDD_HHMMSS.png    # 高度图
    ├── pointcloud_3dproj_YYYYMMDD_HHMMSS.png       # 3D投影
    └── bag_extraction_results/                     # 原始数据
        ├── pointcloud_YYYYMMDD_HHMMSS.csv          # CSV格式点云数据
        ├── pointcloud_YYYYMMDD_HHMMSS.txt          # TXT格式点云数据
        └── statistics_YYYYMMDD_HHMMSS.txt          # 统计报告
```

## 📊 输出结果说明

### 点云数据格式

**CSV/TXT 格式**：
```csv
x,y,z
-968.99,944.73,968.59
-945.21,921.34,945.76
...
```

### 数据范围
- **X轴**：-997.38 到 998.02
- **Y轴**：-997.38 到 998.02
- **Z轴**：-998.91 到 997.18
- **总点数**：83,213 个点

### 可视化说明

| 视图类型 | 文件名模式 | 特点 |
|---------|-----------|------|
| 俯视图 | `pointcloud_topview_*.png` | XY平面分布，清晰展示点云密度 |
| 高度图 | `pointcloud_heightmap_*.png` | 颜色编码Z值，蓝色→红色渐变 |
| 3D投影 | `pointcloud_3dproj_*.png` | 立体视觉效果，展示空间分布 |

## 🔍 使用指南

### 1. 提取新的点云数据

```bash
# 默认读取 rotation.bag
python bag_dump_tool.py

# 自定义参数（可选）
# 可以修改脚本中的 INPUT_BAG 参数来处理其他 bag 文件
```

### 2. 生成新的可视化

```bash
# 自动加载 output/bag_extraction_results/ 中的最新数据
python create_pointcloud_png.py

# 可视化结果会保存在 output/ 目录
```

### 3. 管理输出文件

```bash
# 运行文件管理工具
python organize_outputs.py

# 工具会：
# - 确保 output 目录存在
# - 移动文件到正确位置
# - 转换图片格式（如需要）
# - 提供文件统计信息
```

## 🛠️ 技术细节

### 数据处理流程

1. **数据提取**：
   - 直接解析二进制数据
   - 识别连续的 float32 值序列
   - 过滤和验证点云数据

2. **数据优化**：
   - 自动数据采样（大规模点云 → 20,000 点）
   - 数据归一化处理
   - 边界检测和统计分析

3. **可视化生成**：
   - 2D/3D 坐标映射
   - 颜色编码算法
   - 高质量图像渲染

### 性能优化

- **内存管理**：采用流式处理，避免内存溢出
- **数据采样**：根据可视化需求智能采样
- **并行处理**：关键计算优化

## 📝 注意事项

1. **数据文件**：
   - 确保 `rotation.bag` 文件存在于当前目录
   - 文件大小：约 335 MB

2. **依赖要求**：
   - Python 3.6+
   - NumPy
   - Pillow (PIL)

3. **存储空间**：
   - 提取的点云数据：约 8.6 MB
   - 可视化图片：每个约 2-3 KB

4. **执行时间**：
   - 数据提取：约 1-2 分钟（取决于硬件）
   - 可视化生成：约 30-60 秒

## 🚀 扩展功能

### 支持的扩展

1. **其他数据格式**：
   - 可以扩展支持 PLY、OBJ 等 3D 模型格式

2. **更高级的可视化**：
   - 添加交互式可视化功能
   - 支持点云滤波和处理

3. **批处理支持**：
   - 扩展为批量处理多个 bag 文件
   - 自动化报告生成

## 🤝 贡献

欢迎提交 Issue 和 Pull Request 来改进这个项目！

## 📄 许可证

本项目仅供学习和研究使用。

## 📞 联系方式

如有问题，请联系项目维护者。

---

**版本**：1.0.0
**更新日期**：2025-12-02
**功能状态**：稳定可用
