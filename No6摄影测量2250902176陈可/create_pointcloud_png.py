#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
点云数据PNG可视化生成工具
"""

import os
import numpy as np
from datetime import datetime
from PIL import Image, ImageDraw

def load_pointcloud_data(csv_path):
    """加载点云数据"""
    print(f"加载点云数据: {csv_path}")
    
    try:
        # 加载CSV数据
        points = np.loadtxt(csv_path, delimiter=',', usecols=(0, 1, 2))
        print(f"✓ 成功加载 {len(points)} 个点")
        return points
    except Exception as e:
        print(f"✗ 加载失败: {e}")
        
        # 尝试加载TXT数据
        txt_path = csv_path.replace('.csv', '.txt')
        if os.path.exists(txt_path):
            print(f"尝试从TXT文件加载: {txt_path}")
            try:
                points = np.loadtxt(txt_path, delimiter=',', usecols=(0, 1, 2))
                print(f"✓ 成功从TXT加载 {len(points)} 个点")
                return points
            except Exception as e2:
                print(f"✗ TXT加载失败: {e2}")
        
        return None

def normalize_points(points, method='range'):
    """归一化点云数据"""
    if len(points) == 0:
        return points
    
    # 计算边界
    min_vals = points.min(axis=0)
    max_vals = points.max(axis=0)
    ranges = max_vals - min_vals
    
    print(f"点云范围:")
    print(f"  X: {min_vals[0]:.2f} to {max_vals[0]:.2f} (范围: {ranges[0]:.2f})")
    print(f"  Y: {min_vals[1]:.2f} to {max_vals[1]:.2f} (范围: {ranges[1]:.2f})")
    print(f"  Z: {min_vals[2]:.2f} to {max_vals[2]:.2f} (范围: {ranges[2]:.2f})")
    
    if method == 'range':
        # 范围归一化到 [0, 1]
        normalized = (points - min_vals) / ranges
    else:
        # 居中归一化
        center = (min_vals + max_vals) / 2
        scale = max(ranges) / 2
        normalized = (points - center) / scale
        normalized = (normalized + 1) / 2  # 转换到 [0, 1]
    
    # 确保在有效范围内
    normalized = np.clip(normalized, 0, 1)
    
    return normalized

def create_top_view(points, image_size=500, point_size=1):
    """创建俯视图（XY平面）"""
    print(f"\n创建俯视图 (XY平面)")
    
    # 创建白色背景图像
    img = Image.new('RGB', (image_size, image_size), color='white')
    draw = ImageDraw.Draw(img)
    
    # 归一化数据
    normalized = normalize_points(points)
    
    # 绘制点
    drawn_points = 0
    for point in normalized:
        # 映射到图像坐标（注意Y轴翻转）
        x = int(point[0] * (image_size - 1))
        y = int((1 - point[1]) * (image_size - 1))
        
        # 绘制点
        if point_size == 1:
            draw.point((x, y), fill='black')
        else:
            draw.ellipse([x-point_size//2, y-point_size//2, x+point_size//2, y+point_size//2], fill='black')
        
        drawn_points += 1
    
    print(f"✓ 绘制了 {drawn_points} 个点")
    return img

def create_height_map(points, image_size=500):
    """创建高度图（Z值映射为颜色）"""
    print(f"\n创建高度图 (Z值映射为颜色)")
    
    # 创建黑色背景图像
    img = Image.new('RGB', (image_size, image_size), color='black')
    draw = ImageDraw.Draw(img)
    
    # 归一化数据
    normalized = normalize_points(points)
    
    # 创建颜色映射（从蓝色到红色）
    def z_to_color(z):
        # z值范围 [0, 1]
        if z < 0.33:
            # 蓝色到青色
            r = 0
            g = int(z * 3 * 255)
            b = 255
        elif z < 0.66:
            # 青色到黄色
            r = int((z - 0.33) * 3 * 255)
            g = 255
            b = int((0.66 - z) * 3 * 255)
        else:
            # 黄色到红色
            r = 255
            g = int((1 - z) * 3 * 255)
            b = 0
        return (r, g, b)
    
    # 绘制点
    drawn_points = 0
    for point in normalized:
        x = int(point[0] * (image_size - 1))
        y = int((1 - point[1]) * (image_size - 1))
        color = z_to_color(point[2])
        
        draw.point((x, y), fill=color)
        drawn_points += 1
    
    print(f"✓ 绘制了 {drawn_points} 个点")
    return img

def create_3d_projection(points, image_size=500, point_size=1):
    """创建3D投影视图"""
    print(f"\n创建3D投影视图")
    
    # 创建白色背景图像
    img = Image.new('RGB', (image_size, image_size), color='white')
    draw = ImageDraw.Draw(img)
    
    # 归一化数据
    normalized = normalize_points(points)
    
    # 3D到2D的投影变换
    def project_3d_to_2d(x, y, z):
        # 简单的透视投影
        scale = 1 / (1 + z * 0.5)  # 深度缩放
        proj_x = x * scale
        proj_y = y * scale * 0.75  # 垂直缩放
        return proj_x, proj_y
    
    # 绘制点
    drawn_points = 0
    for point in normalized:
        # 投影
        proj_x, proj_y = project_3d_to_2d(point[0], point[1], point[2])
        
        # 映射到图像坐标
        x = int((proj_x + 0.5) * (image_size - 1))
        y = int((1 - proj_y - 0.25) * (image_size - 1))  # 调整垂直位置
        
        # 检查边界
        if 0 <= x < image_size and 0 <= y < image_size:
            # 根据Z值调整颜色（近大远小）
            intensity = int(255 * (1 - point[2] * 0.5))
            color = (intensity, intensity, intensity)  # 灰度
            
            draw.point((x, y), fill=color)
            drawn_points += 1
    
    print(f"✓ 绘制了 {drawn_points} 个点")
    return img

def main():
    """主函数"""
    print(f"{'='*60}\n点云数据PNG可视化生成工具\n{'='*60}")
    
    # 获取当前时间戳
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 输出目录
    output_dir = 'output'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 1. 查找点云数据文件
    csv_files = []
    for file in os.listdir(os.path.join(output_dir, 'bag_extraction_results')):
        if file.endswith('.csv') and 'pointcloud' in file:
            csv_files.append(os.path.join(output_dir, 'bag_extraction_results', file))
    
    if not csv_files:
        print("未找到点云数据文件！")
        return
    
    # 2. 加载点云数据
    csv_path = csv_files[0]
    points = load_pointcloud_data(csv_path)
    
    if points is None:
        print("无法加载点云数据！")
        return
    
    # 3. 数据采样（如果点数太多）
    max_points = 20000
    if len(points) > max_points:
        print(f"\n采样数据: {len(points)} -> {max_points} 个点")
        indices = np.random.choice(len(points), max_points, replace=False)
        points = points[indices]
    
    # 4. 生成多种可视化
    visualizations = [
        ('俯视图', create_top_view, f'pointcloud_topview_{timestamp}.png'),
        ('高度图', create_height_map, f'pointcloud_heightmap_{timestamp}.png'),
        ('3D投影', create_3d_projection, f'pointcloud_3dproj_{timestamp}.png')
    ]
    
    generated_files = []
    
    for name, func, filename in visualizations:
        try:
            print(f"\n{'='*60}")
            print(f"生成 {name}...")
            
            # 创建可视化
            img = func(points)
            
            # 保存图像
            output_path = os.path.join(output_dir, filename)
            img.save(output_path, 'PNG')
            
            # 显示图像信息
            file_size = os.path.getsize(output_path)
            size_str = f"{file_size / 1024:.1f} KB"
            
            print(f"✓ {name} 生成成功")
            print(f"  文件: {filename}")
            print(f"  尺寸: {img.width}x{img.height}")
            print(f"  大小: {size_str}")
            
            generated_files.append((name, filename, file_size))
            
        except Exception as e:
            print(f"✗ {name} 生成失败: {e}")
            import traceback
            traceback.print_exc()
    
    # 5. 显示结果摘要
    print(f"\n{'='*60}")
    print("点云可视化结果摘要")
    print(f"{'='*60}")
    
    for name, filename, size in generated_files:
        size_str = f"{size / 1024:.1f} KB"
        print(f"✓ {name}: {filename} ({size_str})")
    
    print(f"\n所有图片已保存到 output 目录")
    print(f"{'='*60}")

if __name__ == '__main__':
    main()