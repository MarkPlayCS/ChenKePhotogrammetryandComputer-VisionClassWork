#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
超简单点云可视化工具
"""

import os
import numpy as np
from datetime import datetime

def load_pointcloud(file_path):
    """加载点云数据"""
    print(f"{'='*50}\n超简单点云可视化工具\n{'='*50}")
    print(f"加载点云数据: {file_path}")
    
    try:
        # 读取CSV文件
        points = np.loadtxt(file_path, delimiter=',', skiprows=1)
        print(f"成功加载 {points.shape[0]} 个点")
        return points
    except Exception as e:
        print(f"加载错误: {e}")
        return None

def generate_2d_text_representation(points, output_file):
    """生成2D文本表示"""
    print(f"\n生成2D文本表示...")
    
    try:
        # 大幅减少点数以避免内存问题
        max_points = 1000
        if len(points) > max_points:
            indices = np.random.choice(len(points), max_points, replace=False)
            points = points[indices]
        
        print(f"使用 {len(points)} 个点进行表示")
        
        # 获取坐标范围
        x_min, x_max = np.min(points[:, 0]), np.max(points[:, 0])
        y_min, y_max = np.min(points[:, 1]), np.max(points[:, 1])
        
        print(f"坐标范围:")
        print(f"X: [{x_min:.2f}, {x_max:.2f}]")
        print(f"Y: [{y_min:.2f}, {y_max:.2f}]")
        
        # 创建简单的ASCII表示
        grid_size = 100
        grid = np.zeros((grid_size, grid_size), dtype=int)
        
        # 归一化坐标到网格
        x_norm = (points[:, 0] - x_min) / (x_max - x_min)
        y_norm = (points[:, 1] - y_min) / (y_max - y_min)
        
        # 将点映射到网格
        for x, y in zip(x_norm, y_norm):
            grid_x = min(int(x * (grid_size - 1)), grid_size - 1)
            grid_y = min(int(y * (grid_size - 1)), grid_size - 1)
            grid[grid_size - 1 - grid_y, grid_x] += 1
        
        # 生成文本表示
        with open(output_file, 'w') as f:
            f.write(f"Point Cloud 2D Representation\n")
            f.write(f"Total points: {len(points)}\n")
            f.write(f"Grid size: {grid_size}x{grid_size}\n")
            f.write(f"X range: [{x_min:.2f}, {x_max:.2f}]\n")
            f.write(f"Y range: [{y_min:.2f}, {y_max:.2f}]\n")
            f.write(f"{'='*50}\n\n")
            
            # 简单的密度表示
            for row in grid:
                line = ''
                for cell in row:
                    if cell == 0:
                        line += ' '
                    elif cell == 1:
                        line += '.'
                    elif cell < 5:
                        line += '*'
                    else:
                        line += '#'
                f.write(line + '\n')
        
        print(f"✓ 保存文本表示: {output_file}")
        return True
        
    except Exception as e:
        print(f"文本表示错误: {e}")
        return False

def create_statistics_report(points, output_file):
    """创建统计报告"""
    print(f"\n创建统计报告...")
    
    try:
        # 计算基本统计信息
        x = points[:, 0]
        y = points[:, 1]
        z = points[:, 2]
        
        stats = {
            'total_points': len(points),
            'x_min': np.min(x),
            'x_max': np.max(x),
            'x_mean': np.mean(x),
            'x_std': np.std(x),
            'y_min': np.min(y),
            'y_max': np.max(y),
            'y_mean': np.mean(y),
            'y_std': np.std(y),
            'z_min': np.min(z),
            'z_max': np.max(z),
            'z_mean': np.mean(z),
            'z_std': np.std(z),
        }
        
        # 保存统计报告
        with open(output_file, 'w') as f:
            f.write(f"{'='*60}\n")
            f.write(f"点云数据统计报告\n")
            f.write(f"{'='*60}\n\n")
            
            f.write(f"总点数: {stats['total_points']}\n\n")
            
            f.write(f"X坐标统计:\n")
            f.write(f"  最小值: {stats['x_min']:.4f}\n")
            f.write(f"  最大值: {stats['x_max']:.4f}\n")
            f.write(f"  平均值: {stats['x_mean']:.4f}\n")
            f.write(f"  标准差: {stats['x_std']:.4f}\n\n")
            
            f.write(f"Y坐标统计:\n")
            f.write(f"  最小值: {stats['y_min']:.4f}\n")
            f.write(f"  最大值: {stats['y_max']:.4f}\n")
            f.write(f"  平均值: {stats['y_mean']:.4f}\n")
            f.write(f"  标准差: {stats['y_std']:.4f}\n\n")
            
            f.write(f"Z坐标统计:\n")
            f.write(f"  最小值: {stats['z_min']:.4f}\n")
            f.write(f"  最大值: {stats['z_max']:.4f}\n")
            f.write(f"  平均值: {stats['z_mean']:.4f}\n")
            f.write(f"  标准差: {stats['z_std']:.4f}\n\n")
            
            f.write(f"{'='*60}\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        print(f"✓ 保存统计报告: {output_file}")
        
        # 打印简要统计信息
        print(f"\n点云统计摘要:")
        print(f"- 总点数: {stats['total_points']}")
        print(f"- X范围: [{stats['x_min']:.2f}, {stats['x_max']:.2f}]")
        print(f"- Y范围: [{stats['y_min']:.2f}, {stats['y_max']:.2f}]")
        print(f"- Z范围: [{stats['z_min']:.2f}, {stats['z_max']:.2f}]")
        
        return True
        
    except Exception as e:
        print(f"统计报告错误: {e}")
        return False

def create_pgm_image(points, output_file):
    """创建简单的PGM格式图片"""
    print(f"\n创建PGM格式图片...")
    
    try:
        # 使用非常小的网格以避免内存问题
        grid_size = 200
        
        # 大幅减少点数
        max_points = 2000
        if len(points) > max_points:
            indices = np.random.choice(len(points), max_points, replace=False)
            points = points[indices]
        
        print(f"使用 {len(points)} 个点创建图片")
        
        # 获取坐标范围
        x_min, x_max = np.min(points[:, 0]), np.max(points[:, 0])
        y_min, y_max = np.min(points[:, 1]), np.max(points[:, 1])
        
        # 创建密度网格
        grid = np.zeros((grid_size, grid_size), dtype=np.uint8)
        
        # 将点映射到网格并计算密度
        for point in points:
            # 归一化坐标
            x_norm = (point[0] - x_min) / (x_max - x_min)
            y_norm = (point[1] - y_min) / (y_max - y_min)
            
            # 转换到网格坐标
            grid_x = min(int(x_norm * (grid_size - 1)), grid_size - 1)
            grid_y = min(int(y_norm * (grid_size - 1)), grid_size - 1)
            
            # 增加密度（反向Y轴以匹配图像坐标）
            grid[grid_size - 1 - grid_y, grid_x] += 1
        
        # 归一化密度值到0-255
        max_density = np.max(grid)
        if max_density > 0:
            grid = (grid / max_density * 255).astype(np.uint8)
        
        # 创建PGM文件（简单的灰度图像格式）
        with open(output_file, 'wb') as f:
            # PGM文件头
            f.write(f'P5\n{grid_size} {grid_size}\n255\n'.encode())
            # 写入图像数据
            grid.tofile(f)
        
        print(f"✓ 保存PGM图片: {output_file}")
        print(f"  - 图片尺寸: {grid_size}x{grid_size}")
        print(f"  - 格式: PGM (灰度图像)")
        
        return True
        
    except Exception as e:
        print(f"PGM图片错误: {e}")
        return False

def main():
    """主函数"""
    
    # 查找点云数据文件
    output_dir = 'bag_extraction_results'
    csv_files = [f for f in os.listdir(output_dir) if f.startswith('pointcloud_') and f.endswith('.csv')]
    
    if not csv_files:
        print("错误: 未找到点云数据文件")
        return
    
    # 获取最新的文件
    csv_files.sort(reverse=True)
    latest_csv = os.path.join(output_dir, csv_files[0])
    
    # 1. 加载点云数据
    points = load_pointcloud(latest_csv)
    if points is None:
        return
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 2. 生成2D文本表示
    generate_2d_text_representation(points, f'pointcloud_text_2d_{timestamp}.txt')
    
    # 3. 创建统计报告
    create_statistics_report(points, f'pointcloud_statistics_{timestamp}.txt')
    
    # 4. 创建PGM图片
    create_pgm_image(points, f'pointcloud_image_{timestamp}.pgm')
    
    print(f"\n{'='*50}")
    print("可视化完成！")
    print("生成的文件:")
    for f in os.listdir('.'):
        if (f.startswith('pointcloud_') and 
            (f.endswith('.txt') or f.endswith('.pgm'))):
            size_kb = os.path.getsize(f) / 1024
            print(f"- {f} ({size_kb:.1f} KB)")
    print(f"{'='*50}")

if __name__ == '__main__':
    main()