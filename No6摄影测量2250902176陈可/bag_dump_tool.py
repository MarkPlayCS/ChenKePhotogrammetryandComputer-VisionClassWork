#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ROS Bag文件解析工具 - 通用格式解析器
"""

import os
import sys
import struct
import numpy as np
from datetime import datetime
import subprocess

def detect_bag_format(bag_file):
    """检测bag文件格式并尝试不同的解析方法"""
    print(f"{'='*60}\n开始解析bag文件: {bag_file}\n{'='*60}")
    
    if not os.path.isfile(bag_file):
        print(f"错误: 文件不存在: {bag_file}")
        return False
    
    # 获取文件信息
    file_size = os.path.getsize(bag_file) / (1024*1024)
    print(f"文件大小: {file_size:.2f} MB")
    
    # 读取文件头信息进行分析
    try:
        with open(bag_file, 'rb') as f:
            header = f.read(1024)
            
            # 检查文件头特征
            if b'ROS1' in header or b'ros1' in header:
                print("检测到可能是ROS1格式的bag文件")
            elif b'ROS2' in header or b'ros2' in header:
                print("检测到可能是ROS2格式的bag文件")
            else:
                print("未识别出明确的ROS版本标记")
                print("文件头前100个字节:")
                print(' '.join([f'{b:02x}' for b in header[:100]]))
    except Exception as e:
        print(f"读取文件头时出错: {e}")
    
    return True

def try_direct_binary_extraction(bag_file):
    """直接尝试从二进制文件中提取可能的点云数据"""
    print(f"\n{'='*60}\n尝试直接二进制数据提取\n{'='*60}")
    
    try:
        # 读取文件的一部分进行分析
        with open(bag_file, 'rb') as f:
            # 跳过文件头
            f.seek(1024)
            
            # 读取一部分数据
            data = f.read(10 * 1024 * 1024)  # 读取10MB
            print(f"读取了 {len(data):,} 字节的数据进行分析")
        
        # 寻找可能的浮点数据序列 (x,y,z)
        print("搜索可能的点云数据模式...")
        
        # 假设点云数据是连续的float32值
        # 每3个float32组成一个点(x,y,z)
        points = []
        chunk_size = 1024 * 1024  # 每次处理1MB
        
        for i in range(0, len(data) - chunk_size, 1024):
            chunk = data[i:i+chunk_size]
            
            # 寻找连续的float32数据块
            for j in range(0, len(chunk) - 12, 4):  # 12 = 3 * 4字节(float32)
                try:
                    # 尝试解析三个连续的float32值
                    x = struct.unpack_from('<f', chunk, j)[0]
                    y = struct.unpack_from('<f', chunk, j+4)[0]
                    z = struct.unpack_from('<f', chunk, j+8)[0]
                    
                    # 过滤合理范围的点云数据
                    if abs(x) < 1000 and abs(y) < 1000 and abs(z) < 1000 and \
                       not np.isnan(x) and not np.isnan(y) and not np.isnan(z) and \
                       not np.isinf(x) and not np.isinf(y) and not np.isinf(z):
                        points.append([x, y, z])
                except:
                    continue
            
            # 限制最大点数
            if len(points) > 50000:
                break
        
        points = np.array(points)
        print(f"发现 {len(points):,} 个可能的点云点")
        
        if len(points) > 0:
            # 分析点云分布
            print(f"\n点云数据分布:")
            print(f"X范围: [{np.min(points[:,0]):.4f}, {np.max(points[:,0]):.4f}]")
            print(f"Y范围: [{np.min(points[:,1]):.4f}, {np.max(points[:,1]):.4f}]")
            print(f"Z范围: [{np.min(points[:,2]):.4f}, {np.max(points[:,2]):.4f}]")
            
            # 检查数据是否合理（方差不能太小）
            x_var = np.var(points[:,0])
            y_var = np.var(points[:,1])
            z_var = np.var(points[:,2])
            
            print(f"\n数据方差:")
            print(f"X方差: {x_var:.6f}")
            print(f"Y方差: {y_var:.6f}")
            print(f"Z方差: {z_var:.6f}")
            
            # 保存数据
            if x_var > 1e-6 and y_var > 1e-6 and z_var > 1e-6:
                save_pointcloud_data(points)
                return True
            else:
                print("警告: 数据方差太小，可能不是有效的点云数据")
        
    except Exception as e:
        print(f"二进制提取过程中出错: {e}")
        import traceback
        traceback.print_exc()
    
    return False

def save_pointcloud_data(points):
    """保存提取的点云数据"""
    # 创建输出目录
    output_dir = 'output/bag_extraction_results'
    os.makedirs(output_dir, exist_ok=True)
    
    # 添加时间戳
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 保存为CSV
    csv_path = os.path.join(output_dir, f'pointcloud_{timestamp}.csv')
    np.savetxt(csv_path, points, delimiter=',', header='x,y,z', comments='')
    print(f"\n{'='*60}")
    print(f"✓ 成功提取并保存了 {len(points):,} 个点")
    print(f"✓ CSV文件保存至: {csv_path}")
    
    # 保存为TXT
    txt_path = os.path.join(output_dir, f'pointcloud_{timestamp}.txt')
    with open(txt_path, 'w') as f:
        for point in points:
            f.write(f'{point[0]:.6f}, {point[1]:.6f}, {point[2]:.6f}\n')
    print(f"✓ TXT文件保存至: {txt_path}")
    
    # 保存统计信息
    stats_path = os.path.join(output_dir, f'statistics_{timestamp}.txt')
    with open(stats_path, 'w') as f:
        f.write(f"点云提取统计信息\n")
        f.write(f"提取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"点云数量: {len(points):,}\n\n")
        f.write(f"坐标范围:\n")
        f.write(f"X: [{np.min(points[:,0]):.4f}, {np.max(points[:,0]):.4f}]\n")
        f.write(f"Y: [{np.min(points[:,1]):.4f}, {np.max(points[:,1]):.4f}]\n")
        f.write(f"Z: [{np.min(points[:,2]):.4f}, {np.max(points[:,2]):.4f}]\n\n")
        f.write(f"坐标均值:\n")
        f.write(f"X: {np.mean(points[:,0]):.4f}\n")
        f.write(f"Y: {np.mean(points[:,1]):.4f}\n")
        f.write(f"Z: {np.mean(points[:,2]):.4f}\n\n")
        f.write(f"坐标方差:\n")
        f.write(f"X: {np.var(points[:,0]):.6f}\n")
        f.write(f"Y: {np.var(points[:,1]):.6f}\n")
        f.write(f"Z: {np.var(points[:,2]):.6f}\n")
    print(f"✓ 统计信息保存至: {stats_path}")
    print(f"{'='*60}")

def main():
    """主函数"""
    print(f"{'='*60}\n  通用Bag文件点云提取工具  \n{'='*60}")
    
    bag_file = 'rotation.bag'
    
    # 1. 检测文件格式
    if not detect_bag_format(bag_file):
        return
    
    # 2. 尝试直接二进制提取
    success = try_direct_binary_extraction(bag_file)
    
    if success:
        print("\n🎉 点云数据提取成功！")
    else:
        print("\n⚠️ 未能成功提取有效点云数据")
        print("\n建议尝试以下方法:")
        print("1. 使用官方ROS工具: rosbag info 和 rostopic echo")
        print("2. 尝试不同的bag解析库")
        print("3. 检查bag文件是否损坏")
    
    print(f"\n{'='*60}\n程序执行完成\n{'='*60}")

if __name__ == '__main__':
    main()