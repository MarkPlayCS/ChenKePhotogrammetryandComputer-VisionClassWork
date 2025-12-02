#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ROS Bag点云数据解析器 (Python脚本版)

此脚本用于解析ROS bag文件中的点云数据，支持：
- Bag文件分析和信息提取
- 点云数据解析
- 点云预处理（离群点去除、降采样）
- 3D可视化
- 统计分析
- 多格式数据保存

使用方法：
    python pointcloud_bag_parser.py

依赖库：
    rosbags, numpy, matplotlib
"""

import os
import sys
import time
import struct
import argparse
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from rosbags.highlevel import AnyReader
from datetime import datetime

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False    # 用来正常显示负号
plt.rcParams['figure.figsize'] = (10, 8)      # 默认图形大小

class Config:
    """配置参数类"""
    # 文件路径
    BAG_FILE = 'rotation.bag'
    OUTPUT_DIR = 'output'
    
    # 点云处理参数
    MAX_POINTS_TO_PROCESS = 50000  # 最大处理点数
    VOXEL_SIZE = 0.1  # 体素降采样体素大小
    REMOVE_OUTLIERS = True  # 是否去除离群点
    OUTLIER_STD_RATIO = 2.0  # 离群点标准差倍数
    
    # 可视化参数
    MAX_POINTS_TO_VISUALIZE = 10000  # 可视化最大点数
    POINT_SIZE = 1  # 点的大小
    
    # ROS消息类型
    POINTCLOUD_MSG_TYPES = ['sensor_msgs/PointCloud2', 'sensor_msgs/PointCloud']
    
    # 支持的PointCloud2数据类型
    DATATYPES = {
        1: ('b', 1),  # INT8
        2: ('B', 1),  # UINT8
        3: ('h', 2),  # INT16
        4: ('H', 2),  # UINT16
        5: ('i', 4),  # INT32
        6: ('I', 4),  # UINT32
        7: ('f', 4),  # FLOAT32
        8: ('d', 8)   # FLOAT64
    }

def get_bag_info(bag_path):
    """获取bag文件的基本信息和topic列表"""
    print(f"{'-'*60}\n正在读取bag文件: {bag_path}\n{'-'*60}")
    
    # 检查文件是否存在
    if not os.path.isfile(bag_path):
        raise FileNotFoundError(f"Bag文件不存在: {bag_path}")
    
    # 获取文件大小
    file_size = os.path.getsize(bag_path) / (1024*1024)  # MB
    print(f"文件大小: {file_size:.2f} MB")
    
    topics_info = {}  # 存储每个topic的信息
    message_count = 0
    pointcloud_topics = []  # 存储点云相关的topic
    
    try:
        # 使用绝对路径
        abs_bag_path = os.path.abspath(bag_path)
        print(f"使用绝对路径: {abs_bag_path}")
        with AnyReader([abs_bag_path]) as reader:
            print(f"\nBag文件中的所有Topics:\n")
            print(f"{'Topic名称':<40} {'消息类型':<40} {'消息数量':<10}\n{'-'*90}")
            
            # 遍历所有连接获取topic信息
            for connection in reader.connections:
                topic = connection.topic
                msg_type = connection.msgtype
                
                # 统计消息数量
                count = 0
                for _, _, _ in reader.messages(connections=[connection]):
                    count += 1
                    message_count += 1
                
                topics_info[topic] = {'type': msg_type, 'count': count}
                print(f"{topic:<40} {msg_type:<40} {count:<10}")
                
                # 检查是否为点云topic
                for pc_type in Config.POINTCLOUD_MSG_TYPES:
                    if pc_type in msg_type:
                        pointcloud_topics.append(topic)
                        break
        
            print(f"{'-'*90}\n总消息数量: {message_count}\n")
        
            # 打印点云topic信息
            if pointcloud_topics:
                print(f"找到 {len(pointcloud_topics)} 个点云相关的topic:\n")
                for i, topic in enumerate(pointcloud_topics, 1):
                    print(f"[{i}] {topic} ({topics_info[topic]['type']}) - {topics_info[topic]['count']} 条消息")
            else:
                print("未找到明显的点云topic，将尝试解析所有可能的topic")
    
    except Exception as e:
        print(f"读取bag文件时出错: {e}")
    
    return topics_info, pointcloud_topics

def parse_pointcloud2_message(msg_data):
    """解析sensor_msgs/PointCloud2消息"""
    print(f"\n解析PointCloud2消息...")
    
    try:
        # 提取基本信息
        height = msg_data.height
        width = msg_data.width
        is_dense = msg_data.is_dense
        point_count = height * width
        
        print(f"点云尺寸: {height}x{width}, 总点数: {point_count}")
        print(f"是否密集点云: {'是' if is_dense else '否'}")
        
        # 获取字段信息
        fields = msg_data.fields
        point_step = msg_data.point_step
        row_step = msg_data.row_step
        
        print(f"点步长: {point_step}字节, 行步长: {row_step}字节")
        print(f"字段数量: {len(fields)}")
        
        # 查找x, y, z字段偏移量和数据类型
        x_offset, y_offset, z_offset = -1, -1, -1
        x_type, y_type, z_type = 'f', 'f', 'f'  # 默认float32
        
        print("\n详细字段信息:\n")
        for field in fields:
            dtype_info = Config.DATATYPES.get(field.datatype, ('u', 1))
            print(f"  - {field.name}: offset={field.offset}, datatype={field.datatype} ({dtype_info[0]}, {dtype_info[1]}字节)")
            
            if field.name == 'x':
                x_offset = field.offset
                if field.datatype in Config.DATATYPES:
                    x_type = Config.DATATYPES[field.datatype][0]
            elif field.name == 'y':
                y_offset = field.offset
                if field.datatype in Config.DATATYPES:
                    y_type = Config.DATATYPES[field.datatype][0]
            elif field.name == 'z':
                z_offset = field.offset
                if field.datatype in Config.DATATYPES:
                    z_type = Config.DATATYPES[field.datatype][0]
        
        # 检查是否找到必要的字段
        if x_offset < 0 or y_offset < 0 or z_offset < 0:
            print("错误: 无法找到x, y, z字段")
            return None
        
        print(f"\n坐标字段类型: x={x_type}, y={y_type}, z={z_type}")
        
        # 读取数据缓冲区
        data = msg_data.data
        print(f"数据缓冲区大小: {len(data)} 字节")
        
        # 限制处理点数
        max_points = min(point_count, Config.MAX_POINTS_TO_PROCESS)
        print(f"将处理前 {max_points} 个点...")
        
        # 解析点云数据
        points = []
        start_time = time.time()
        
        for i in range(max_points):
            # 计算点的起始位置
            start_idx = i * point_step
            
            try:
                # 提取坐标值
                x = struct.unpack_from(f'<{x_type}', data, start_idx + x_offset)[0]
                y = struct.unpack_from(f'<{y_type}', data, start_idx + y_offset)[0]
                z = struct.unpack_from(f'<{z_type}', data, start_idx + z_offset)[0]
                
                # 转换为float类型
                x, y, z = float(x), float(y), float(z)
                
                # 过滤无效点
                if not is_dense and (np.isnan(x) or np.isnan(y) or np.isnan(z) or 
                                    np.isinf(x) or np.isinf(y) or np.isinf(z)):
                    continue
                
                points.append([x, y, z])
                
            except Exception as e:
                # 如果解析失败，尝试使用默认float32格式
                try:
                    x = struct.unpack_from('<f', data, start_idx + x_offset)[0]
                    y = struct.unpack_from('<f', data, start_idx + y_offset)[0]
                    z = struct.unpack_from('<f', data, start_idx + z_offset)[0]
                    points.append([x, y, z])
                except:
                    continue
        
        elapsed_time = time.time() - start_time
        print(f"解析完成，耗时: {elapsed_time:.2f} 秒")
        print(f"成功解析了 {len(points)} 个有效点")
        
        return np.array(points)
        
    except Exception as e:
        print(f"解析点云数据时出错: {e}")
        print("尝试获取原始消息信息...")
        print(f"消息类型: {type(msg_data).__name__}")
        print(f"可用属性: {dir(msg_data)}")
        return None

def extract_pointclouds_from_bag(bag_path, topics_info, pointcloud_topics):
    """从bag文件中提取所有点云数据"""
    print(f"\n{'='*80}\n开始从bag文件中提取点云数据\n{'='*80}\n")
    
    all_points = []
    processed_topics = 0
    
    try:
        # 使用绝对路径
        abs_bag_path = os.path.abspath(bag_path)
        with AnyReader([abs_bag_path]) as reader:
            # 确定要处理的topics
            topics_to_process = []
            
            if pointcloud_topics:
                # 只处理已知的点云topics
                for connection in reader.connections:
                    if connection.topic in pointcloud_topics:
                        topics_to_process.append(connection)
            else:
                # 处理所有可能的topics
                topics_to_process = list(reader.connections)[:3]  # 限制处理数量
            
            # 处理每个topic
            for connection in topics_to_process:
                topic = connection.topic
                msg_type = connection.msgtype
                processed_topics += 1
                
                print(f"\n[{processed_topics}/{len(topics_to_process)}] 处理Topic: {topic}\n类型: {msg_type}\n")
                
                # 读取消息
                msg_count = 0
                max_messages = 1  # 每个topic只处理第一个消息
                
                for timestamp, topic_name, rawdata in reader.messages(connections=[connection]):
                    try:
                        # 反序列化消息
                        msg = reader.deserialize(rawdata, msg_type)
                        
                        # 转换时间戳格式
                        time_str = datetime.fromtimestamp(float(str(timestamp))/1e9).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
                        print(f"  解析消息 #{msg_count+1}，时间戳: {time_str}")
                        
                        # 解析点云数据
                        if 'PointCloud2' in msg_type:
                            points = parse_pointcloud2_message(msg)
                            if points is not None and len(points) > 0:
                                all_points.append(points)
                                print(f"  ✓ 成功提取点云数据\n")
                        else:
                            print(f"  警告: 不支持的消息类型，跳过解析")
                            print(f"  消息属性: {dir(msg)}")
                        
                    except Exception as e:
                        print(f"  处理消息时出错: {e}\n")
                    
                    msg_count += 1
                    if msg_count >= max_messages:
                        break
    
    except Exception as e:
        print(f"处理bag文件时出错: {e}")
    
    # 合并所有点云数据
    if all_points:
        combined_points = np.vstack(all_points)
        print(f"\n{'='*80}\n点云数据提取完成!\n{'='*80}")
        print(f"总共提取了 {combined_points.shape[0]} 个点")
        print(f"点云形状: {combined_points.shape}")
        return combined_points
    else:
        print(f"\n{'='*80}\n未能提取有效的点云数据!\n{'='*80}")
        print("建议: 检查点云消息类型或尝试手动指定正确的topic")
        return None

def preprocess_pointcloud(points, voxel_size=None, remove_outliers=False, std_ratio=2.0):
    """对点云数据进行预处理"""
    if points is None or len(points) == 0:
        return points
    
    print(f"\n{'='*60}\n开始点云预处理\n{'='*60}")
    print(f"预处理前点数: {len(points)}")
    
    processed_points = points.copy()
    
    # 1. 去除离群点
    if remove_outliers:
        print("执行离群点去除...")
        start_time = time.time()
        
        # 计算坐标统计信息
        mean = np.mean(processed_points, axis=0)
        std = np.std(processed_points, axis=0)
        
        # 创建掩码保留正常点
        mask = np.all(np.abs(processed_points - mean) <= std_ratio * std, axis=1)
        filtered_points = processed_points[mask]
        
        elapsed = time.time() - start_time
        print(f"离群点去除完成，耗时: {elapsed:.2f}秒")
        print(f"去除离群点后点数: {len(filtered_points)} (减少 {len(processed_points) - len(filtered_points)} 个点)")
        
        processed_points = filtered_points
    
    # 2. 体素降采样
    if voxel_size is not None and voxel_size > 0:
        print(f"执行体素降采样 (体素大小: {voxel_size})...")
        start_time = time.time()
        
        # 计算每个点的体素索引
        voxel_indices = np.floor(processed_points / voxel_size).astype(int)
        
        # 使用字典记录每个体素中的点
        voxel_dict = {}
        for i, voxel_idx in enumerate(voxel_indices):
            voxel_key = tuple(voxel_idx)
            if voxel_key not in voxel_dict:
                voxel_dict[voxel_key] = processed_points[i]
        
        downsampled_points = np.array(list(voxel_dict.values()))
        
        elapsed = time.time() - start_time
        print(f"体素降采样完成，耗时: {elapsed:.2f}秒")
        print(f"降采样后点数: {len(downsampled_points)} (减少 {len(processed_points) - len(downsampled_points)} 个点)")
        
        processed_points = downsampled_points
    
    # 3. 坐标范围统计
    min_coords = np.min(processed_points, axis=0)
    max_coords = np.max(processed_points, axis=0)
    ranges = max_coords - min_coords
    
    print(f"\n预处理后点云统计信息:")
    print(f"X轴范围: [{min_coords[0]:.4f}, {max_coords[0]:.4f}] ({ranges[0]:.4f})")
    print(f"Y轴范围: [{min_coords[1]:.4f}, {max_coords[1]:.4f}] ({ranges[1]:.4f})")
    print(f"Z轴范围: [{min_coords[2]:.4f}, {max_coords[2]:.4f}] ({ranges[2]:.4f})")
    print(f"{'='*60}")
    
    return processed_points

def visualize_pointcloud(points, title='点云可视化', max_points=10000, point_size=1):
    """可视化点云数据"""
    if points is None or len(points) == 0:
        print("没有可可视化的点云数据")
        return
    
    # 采样点以提高性能
    if len(points) > max_points:
        print(f"对 {len(points)} 个点进行随机采样，保留 {max_points} 个点进行可视化...")
        indices = np.random.choice(len(points), max_points, replace=False)
        sample_points = points[indices]
    else:
        sample_points = points
        print(f"可视化 {len(points)} 个点...")
    
    # 1. 3D视图
    print("创建3D点云视图...")
    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection='3d')
    
    # 绘制点云，使用z坐标作为颜色
    scatter = ax.scatter(
        sample_points[:, 0], sample_points[:, 1], sample_points[:, 2],
        c=sample_points[:, 2],
        cmap='viridis',
        s=point_size,
        alpha=0.7
    )
    
    # 添加颜色条和标签
    cbar = plt.colorbar(scatter, ax=ax)
    cbar.set_label('Z坐标值')
    
    ax.set_xlabel('X轴')
    ax.set_ylabel('Y轴')
    ax.set_zlabel('Z轴')
    ax.set_title(f'{title} - 3D视图')
    
    # 设置坐标轴范围一致
    all_coords = sample_points.flatten()
    min_coord, max_coord = np.min(all_coords), np.max(all_coords)
    range_coord = max(abs(min_coord), abs(max_coord)) * 1.1
    
    ax.set_xlim(-range_coord, range_coord)
    ax.set_ylim(-range_coord, range_coord)
    ax.set_zlim(-range_coord, range_coord)
    
    # 设置视角
    ax.view_init(elev=30, azim=45)
    
    ax.grid(True, linestyle='--', alpha=0.3)
    plt.tight_layout()
    
    # 2. 俯视图 (XY平面)
    print("创建俯视图...")
    fig2 = plt.figure(figsize=(10, 8))
    plt.scatter(
        sample_points[:, 0], sample_points[:, 1],
        c=sample_points[:, 2],
        cmap='viridis',
        s=point_size * 2,
        alpha=0.7
    )
    
    plt.colorbar(label='Z坐标值')
    plt.xlabel('X轴')
    plt.ylabel('Y轴')
    plt.title(f'{title} - 俯视图 (XY平面)')
    plt.axis('equal')
    plt.grid(True, linestyle='--', alpha=0.3)
    plt.tight_layout()
    
    # 3. 侧视图 (XZ平面)
    print("创建侧视图...")
    fig3 = plt.figure(figsize=(10, 8))
    plt.scatter(
        sample_points[:, 0], sample_points[:, 2],
        c=sample_points[:, 1],
        cmap='plasma',
        s=point_size * 2,
        alpha=0.7
    )
    
    plt.colorbar(label='Y坐标值')
    plt.xlabel('X轴')
    plt.ylabel('Z轴')
    plt.title(f'{title} - 侧视图 (XZ平面)')
    plt.axis('equal')
    plt.grid(True, linestyle='--', alpha=0.3)
    plt.tight_layout()
    
    # 显示所有图像
    print("显示所有可视化图像...")
    plt.show()

def analyze_pointcloud_statistics(points):
    """分析点云数据的统计特征"""
    if points is None or len(points) == 0:
        print("没有可分析的点云数据")
        return None
    
    print(f"\n{'='*60}\n点云数据统计分析\n{'='*60}\n")
    
    # 基本统计
    num_points = len(points)
    x_min, y_min, z_min = np.min(points, axis=0)
    x_max, y_max, z_max = np.max(points, axis=0)
    x_mean, y_mean, z_mean = np.mean(points, axis=0)
    x_std, y_std, z_std = np.std(points, axis=0)
    
    # 计算分布范围和中心
    ranges = [x_max-x_min, y_max-y_min, z_max-z_min]
    center = [x_mean, y_mean, z_mean]
    extent = max(ranges)  # 点云整体范围
    
    # 计算点云密度估计
    volume = ranges[0] * ranges[1] * ranges[2] if all(r > 0 for r in ranges) else 1
    point_density = num_points / volume
    
    # 打印统计结果
    print(f"基本信息:")
    print(f"  总点数: {num_points:,}")
    print(f"  点云范围: {extent:.4f}")
    print(f"  估计密度: {point_density:.2f} 点/立方单位")
    
    print(f"\n坐标范围:")
    print(f"  X轴: [{x_min:.4f}, {x_max:.4f}] (范围: {ranges[0]:.4f})")
    print(f"  Y轴: [{y_min:.4f}, {y_max:.4f}] (范围: {ranges[1]:.4f})")
    print(f"  Z轴: [{z_min:.4f}, {z_max:.4f}] (范围: {ranges[2]:.4f})")
    
    print(f"\n统计特征:")
    print(f"  中心点: [{center[0]:.4f}, {center[1]:.4f}, {center[2]:.4f}]")
    print(f"  X轴: 均值={x_mean:.4f}, 标准差={x_std:.4f}\n        变异系数={x_std/x_mean if x_mean !=0 else float('inf'):.4f}")
    print(f"  Y轴: 均值={y_mean:.4f}, 标准差={y_std:.4f}\n        变异系数={y_std/y_mean if y_mean !=0 else float('inf'):.4f}")
    print(f"  Z轴: 均值={z_mean:.4f}, 标准差={z_std:.4f}\n        变异系数={z_std/z_mean if z_mean !=0 else float('inf'):.4f}")
    
    # 计算相关性
    correlation_matrix = np.corrcoef(points.T)
    print(f"\n坐标相关性矩阵:")
    print(f"  X-Y相关系数: {correlation_matrix[0,1]:.4f}")
    print(f"  X-Z相关系数: {correlation_matrix[0,2]:.4f}")
    print(f"  Y-Z相关系数: {correlation_matrix[1,2]:.4f}")
    
    # 绘制坐标分布直方图
    print(f"\n绘制坐标分布直方图...")
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    
    # X坐标分布
    axes[0].hist(points[:, 0], bins=50, alpha=0.7, color='blue', edgecolor='black')
    axes[0].axvline(x_mean, color='red', linestyle='--', label=f'均值: {x_mean:.4f}')
    axes[0].set_xlabel('X坐标')
    axes[0].set_ylabel('点数')
    axes[0].set_title('X坐标分布')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Y坐标分布
    axes[1].hist(points[:, 1], bins=50, alpha=0.7, color='green', edgecolor='black')
    axes[1].axvline(y_mean, color='red', linestyle='--', label=f'均值: {y_mean:.4f}')
    axes[1].set_xlabel('Y坐标')
    axes[1].set_ylabel('点数')
    axes[1].set_title('Y坐标分布')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    # Z坐标分布
    axes[2].hist(points[:, 2], bins=50, alpha=0.7, color='purple', edgecolor='black')
    axes[2].axvline(z_mean, color='red', linestyle='--', label=f'均值: {z_mean:.4f}')
    axes[2].set_xlabel('Z坐标')
    axes[2].set_ylabel('点数')
    axes[2].set_title('Z坐标分布')
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # 绘制散点图矩阵
    print("绘制坐标散点图矩阵...")
    fig2, axes2 = plt.subplots(2, 2, figsize=(12, 10))
    
    # XY散点图
    axes2[0, 0].scatter(points[:, 0], points[:, 1], s=1, alpha=0.5, c='blue')
    axes2[0, 0].set_xlabel('X')
    axes2[0, 0].set_ylabel('Y')
    axes2[0, 0].set_title('X-Y散点图')
    axes2[0, 0].grid(True, alpha=0.3)
    
    # XZ散点图
    axes2[0, 1].scatter(points[:, 0], points[:, 2], s=1, alpha=0.5, c='green')
    axes2[0, 1].set_xlabel('X')
    axes2[0, 1].set_ylabel('Z')
    axes2[0, 1].set_title('X-Z散点图')
    axes2[0, 1].grid(True, alpha=0.3)
    
    # YZ散点图
    axes2[1, 0].scatter(points[:, 1], points[:, 2], s=1, alpha=0.5, c='purple')
    axes2[1, 0].set_xlabel('Y')
    axes2[1, 0].set_ylabel('Z')
    axes2[1, 0].set_title('Y-Z散点图')
    axes2[1, 0].grid(True, alpha=0.3)
    
    # 相关性热图
    im = axes2[1, 1].imshow(correlation_matrix, cmap='coolwarm', vmin=-1, vmax=1)
    cbar = plt.colorbar(im, ax=axes2[1, 1])
    cbar.set_label('相关系数')
    
    # 添加标签
    labels = ['X', 'Y', 'Z']
    axes2[1, 1].set_xticks(np.arange(len(labels)))
    axes2[1, 1].set_yticks(np.arange(len(labels)))
    axes2[1, 1].set_xticklabels(labels)
    axes2[1, 1].set_yticklabels(labels)
    
    # 在热图上添加数值
    for i in range(len(labels)):
        for j in range(len(labels)):
            text_color = 'white' if abs(correlation_matrix[i, j]) > 0.5 else 'black'
            axes2[1, 1].text(j, i, f'{correlation_matrix[i, j]:.2f}',
                          ha='center', va='center', color=text_color, fontsize=12)
    
    axes2[1, 1].set_title('相关性矩阵')
    
    plt.tight_layout()
    plt.show()
    
    # 返回统计结果
    stats = {
        'num_points': num_points,
        'min_coords': [x_min, y_min, z_min],
        'max_coords': [x_max, y_max, z_max],
        'mean_coords': [x_mean, y_mean, z_mean],
        'std_coords': [x_std, y_std, z_std],
        'center': center,
        'extent': extent,
        'correlation_matrix': correlation_matrix
    }
    
    print(f"{'='*60}\n")
    return stats

def save_pointcloud_data(points, base_filename='pointcloud_data', output_dir='.'):
    """保存点云数据为多种格式"""
    if points is None or len(points) == 0:
        print("没有可保存的点云数据")
        return False
    
    print(f"\n{'='*60}\n保存点云数据\n{'='*60}")
    print(f"输出目录: {output_dir}")
    
    # 确保输出目录存在
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"创建输出目录: {output_dir}")
    
    # 添加时间戳以避免覆盖
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename_with_timestamp = f'{base_filename}_{timestamp}'
    
    save_results = []
    
    try:
        # 1. CSV格式
        csv_path = os.path.join(output_dir, f'{filename_with_timestamp}.csv')
        np.savetxt(csv_path, points, delimiter=',', header='x,y,z', comments='')
        save_results.append(f'CSV格式: {csv_path} ({os.path.getsize(csv_path)/1024:.2f} KB)')
        
        # 2. PLY格式
        ply_path = os.path.join(output_dir, f'{filename_with_timestamp}.ply')
        with open(ply_path, 'w') as f:
            # PLY头信息
            f.write('ply\n')
            f.write('format ascii 1.0\n')
            f.write(f'element vertex {len(points)}\n')
            f.write('property float x\n')
            f.write('property float y\n')
            f.write('property float z\n')
            f.write('end_header\n')
            
            # 写入点数据
            for point in points:
                f.write(f'{point[0]:.6f} {point[1]:.6f} {point[2]:.6f}\n')
        save_results.append(f'PLY格式: {ply_path} ({os.path.getsize(ply_path)/1024:.2f} KB)')
        
        # 3. NumPy格式
        npy_path = os.path.join(output_dir, f'{filename_with_timestamp}.npy')
        np.save(npy_path, points)
        save_results.append(f'NumPy格式: {npy_path} ({os.path.getsize(npy_path)/1024:.2f} KB)')
        
        # 4. TXT格式（更易读）
        txt_path = os.path.join(output_dir, f'{filename_with_timestamp}.txt')
        with open(txt_path, 'w') as f:
            f.write('# 点云数据\n')
            f.write('# x, y, z\n')
            for point in points:
                f.write(f'{point[0]:.6f}, {point[1]:.6f}, {point[2]:.6f}\n')
        save_results.append(f'TXT格式: {txt_path} ({os.path.getsize(txt_path)/1024:.2f} KB)')
        
        # 5. 生成元数据文件
        meta_path = os.path.join(output_dir, f'{filename_with_timestamp}_meta.txt')
        with open(meta_path, 'w') as f:
            f.write('点云数据元信息\n')
            f.write(f'生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n')
            f.write(f'原始文件: {Config.BAG_FILE}\n')
            f.write(f'点数: {len(points)}\n')
            f.write(f'坐标范围:\n')
            f.write(f'  X: [{np.min(points[:,0]):.6f}, {np.max(points[:,0]):.6f}]\n')
            f.write(f'  Y: [{np.min(points[:,1]):.6f}, {np.max(points[:,1]):.6f}]\n')
            f.write(f'  Z: [{np.min(points[:,2]):.6f}, {np.max(points[:,2]):.6f}]\n')
        save_results.append(f'元数据文件: {meta_path}')
        
    except Exception as e:
        print(f"保存数据时出错: {e}")
        return False
    
    # 打印保存结果
    print(f"\n保存结果:\\n{'-'*50}")
    for result in save_results:
        print(f"✓ {result}")
    print(f"{'-'*50}\n总计保存了 {len(save_results)} 个文件")
    
    return True

def generate_summary_report(topics_info, pointcloud_topics, pointcloud_data, processed_pointcloud, statistics, save_success):
    """生成点云解析总结报告"""
    print(f'\n{"="*80}\n点云数据解析任务总结报告\n{"="*80}\n')
    
    # 1. 数据读取总结
    print(f'1. 数据读取:')
    print(f'   - 源文件: {Config.BAG_FILE}')
    print(f'   - 发现 {len(topics_info)} 个topic')
    if pointcloud_topics:
        print(f'   - 识别到 {len(pointcloud_topics)} 个点云相关topic')
        for i, topic in enumerate(pointcloud_topics, 1):
            print(f'     [{i}] {topic} ({topics_info[topic]['type']})')
    
    # 2. 点云提取总结
    print(f'\n2. 点云提取:')
    if pointcloud_data is not None:
        print(f'   - 成功提取 {pointcloud_data.shape[0]:,} 个点')
    else:
        print(f'   - 未能提取有效的点云数据')
    
    # 3. 数据预处理总结
    print(f'\n3. 数据预处理:')
    if pointcloud_data is not None and processed_pointcloud is not None:
        print(f'   - 预处理前点数: {len(pointcloud_data):,}')
        print(f'   - 预处理后点数: {len(processed_pointcloud):,}')
        print(f'   - 处理方法: {"体素降采样" if Config.VOXEL_SIZE > 0 else "无降采样"}, {"离群点去除" if Config.REMOVE_OUTLIERS else "无离群点去除"}')
    
    # 4. 统计分析总结
    print(f'\n4. 统计分析:')
    if statistics is not None:
        print(f'   - 点云范围: {statistics['extent']:.4f}')
        print(f'   - 中心点: [{statistics['center'][0]:.4f}, {statistics['center'][1]:.4f}, {statistics['center'][2]:.4f}]')
        print(f'   - X-Y相关系数: {statistics['correlation_matrix'][0,1]:.4f}')
    
    # 5. 数据保存总结
    print(f'\n5. 数据保存:')
    if save_success:
        print(f'   - 保存目录: {Config.OUTPUT_DIR}')
        print(f'   - 保存格式: CSV, PLY, NumPy, TXT')
    
    print(f'\n{"="*80}\n')
    print(f'使用说明:')
    print(f'- 可以修改配置部分调整各种参数以优化处理结果')
    print(f'- 保存的PLY文件可以用MeshLab、CloudCompare等软件打开')
    print(f'- CSV和TXT文件可以用Excel或文本编辑器查看')
    print(f'- NumPy文件可以在Python中直接加载进行进一步处理')
    
    if pointcloud_data is None:
        print(f'\n提示: 如果点云解析失败，请检查:')
        print(f'1. 确认bag文件中的点云topic名称和类型')
        print(f'2. 可能需要根据实际消息格式调整解析代码')
        print(f'3. 尝试安装ros-numpy等额外库以获得更好的兼容性')
    
    print(f'\n{"="*80}\n解析完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n{"="*80}')

def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='ROS Bag点云数据解析器')
    parser.add_argument('--bag', type=str, default=Config.BAG_FILE, help='Bag文件路径')
    parser.add_argument('--output', type=str, default=Config.OUTPUT_DIR, help='输出目录')
    parser.add_argument('--max-points', type=int, default=Config.MAX_POINTS_TO_PROCESS, help='最大处理点数')
    parser.add_argument('--voxel-size', type=float, default=Config.VOXEL_SIZE, help='体素降采样体素大小')
    parser.add_argument('--no-outliers', action='store_true', help='禁用离群点去除')
    parser.add_argument('--no-visualization', action='store_true', help='禁用可视化')
    
    return parser.parse_args()

def main():
    """主函数"""
    print(f'{"="*80}\n  ROS Bag点云数据解析器 (Python脚本版)  \n{"="*80}')
    
    # 解析命令行参数
    args = parse_arguments()
    
    # 更新配置
    Config.BAG_FILE = args.bag
    Config.OUTPUT_DIR = args.output
    Config.MAX_POINTS_TO_PROCESS = args.max_points
    Config.VOXEL_SIZE = args.voxel_size
    Config.REMOVE_OUTLIERS = not args.no_outliers
    
    # 创建输出目录
    if not os.path.exists(Config.OUTPUT_DIR):
        os.makedirs(Config.OUTPUT_DIR)
        print(f"创建输出目录: {Config.OUTPUT_DIR}")
    
    try:
        # 1. 获取bag文件信息
        topics_info, pointcloud_topics = get_bag_info(Config.BAG_FILE)
        
        # 2. 提取点云数据
        pointcloud_data = extract_pointclouds_from_bag(Config.BAG_FILE, topics_info, pointcloud_topics)
        
        # 3. 预处理点云数据
        if pointcloud_data is not None:
            processed_pointcloud = preprocess_pointcloud(
                pointcloud_data,
                voxel_size=Config.VOXEL_SIZE,
                remove_outliers=Config.REMOVE_OUTLIERS,
                std_ratio=Config.OUTLIER_STD_RATIO
            )
        else:
            processed_pointcloud = None
        
        # 4. 可视化点云（如果启用）
        if not args.no_visualization and processed_pointcloud is not None:
            visualize_pointcloud(
                processed_pointcloud,
                title='预处理后的点云',
                max_points=Config.MAX_POINTS_TO_VISUALIZE,
                point_size=Config.POINT_SIZE
            )
        
        # 5. 统计分析
        statistics = None
        if processed_pointcloud is not None:
            statistics = analyze_pointcloud_statistics(processed_pointcloud)
        
        # 6. 保存点云数据
        save_success = False
        if processed_pointcloud is not None:
            save_success = save_pointcloud_data(
                processed_pointcloud,
                base_filename='extracted_pointcloud',
                output_dir=Config.OUTPUT_DIR
            )
        
        # 7. 生成总结报告
        generate_summary_report(topics_info, pointcloud_topics, pointcloud_data, 
                              processed_pointcloud, statistics, save_success)
        
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"\n程序执行出错: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n程序执行完成")

if __name__ == '__main__':
    main()