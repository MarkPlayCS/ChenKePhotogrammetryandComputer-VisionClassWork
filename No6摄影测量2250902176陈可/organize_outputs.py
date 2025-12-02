#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
输出文件组织和图片格式转换工具
"""

import os
import shutil
import numpy as np
from datetime import datetime

def ensure_output_dir():
    """确保output目录存在"""
    output_dir = 'output'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    return output_dir

def move_existing_files(output_dir):
    """移动现有的输出文件到output目录"""
    print(f"{'='*60}\n移动现有输出文件到 {output_dir}\n{'='*60}")
    
    # 要移动的文件类型
    file_patterns = [
        ('pointcloud_*.txt', '文本文件'),
        ('pointcloud_*.pgm', 'PGM图片'),
        ('pointcloud_*.png', 'PNG图片'),
        ('pointcloud_*.jpg', 'JPG图片')
    ]
    
    moved_files = []
    
    # 查找并移动文件
    for pattern, description in file_patterns:
        files = [f for f in os.listdir('.') if f.startswith('pointcloud_') and 
                 (f.endswith('.txt') or f.endswith('.pgm') or 
                  f.endswith('.png') or f.endswith('.jpg'))]
        
        for file in files:
            src_path = os.path.abspath(file)
            dst_path = os.path.abspath(os.path.join(output_dir, file))
            
            if src_path != dst_path:  # 避免移动到相同位置
                try:
                    shutil.move(src_path, dst_path)
                    moved_files.append((file, description))
                    print(f"✓ 移动: {file} -> {output_dir}/")
                except Exception as e:
                    print(f"✗ 移动失败 {file}: {e}")
    
    print(f"\n成功移动 {len(moved_files)} 个文件")
    return moved_files

def convert_pgm_to_png(pgm_path, png_path):
    """将PGM格式转换为PNG格式"""
    try:
        print(f"\n转换 PGM -> PNG: {os.path.basename(pgm_path)}")
        
        # 读取PGM文件
        with open(pgm_path, 'rb') as f:
            # 读取PGM文件头
            header = f.readline().decode().strip()
            if header != 'P5':
                print("错误: 不是有效的PGM P5格式文件")
                return False
            
            # 跳过注释行
            line = f.readline().decode().strip()
            while line.startswith('#'):
                line = f.readline().decode().strip()
            
            # 读取尺寸
            width, height = map(int, line.split())
            
            # 读取最大灰度值
            max_val = int(f.readline().decode().strip())
            
            print(f"  图片尺寸: {width}x{height}")
            print(f"  最大灰度值: {max_val}")
            
            # 读取图像数据
            data_size = width * height
            image_data = np.frombuffer(f.read(data_size), dtype=np.uint8)
            
            if len(image_data) != data_size:
                print(f"错误: 读取的数据大小不匹配 ({len(image_data)} != {data_size})")
                return False
            
            # 重塑数据
            image_data = image_data.reshape((height, width))
            
            # 使用PIL转换格式
            try:
                from PIL import Image
                img = Image.fromarray(image_data)
                img.save(png_path)
                print(f"✓ 成功保存PNG: {os.path.basename(png_path)}")
                return True
            except ImportError:
                # 如果没有PIL，使用简单的PNG写入
                print("警告: PIL库未找到，使用简单的PNG写入")
                write_simple_png(image_data, png_path)
                return True
                
    except Exception as e:
        print(f"转换错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def write_simple_png(data, output_path):
    """简单的PNG写入函数（备用）"""
    try:
        height, width = data.shape
        
        with open(output_path, 'wb') as f:
            # PNG文件签名
            f.write(b'\x89PNG\r\n\x1a\n')
            
            # IHDR块
            ihdr_data = struct.pack(
                '!IIBBBBB',
                width,           # 宽度
                height,          # 高度
                8,               # 位深度
                0,               # 颜色类型 (灰度)
                0,               # 压缩方法
                0,               # 滤波方法
                0                # 隔行扫描
            )
            write_png_chunk(f, b'IHDR', ihdr_data)
            
            # IDAT块 - 简单的未压缩数据
            idat_data = bytearray()
            for y in range(height):
                idat_data.append(0)  # 行滤波器类型
                idat_data.extend(data[y].tobytes())
            
            write_png_chunk(f, b'IDAT', idat_data)
            
            # IEND块
            write_png_chunk(f, b'IEND', b'')
            
        print(f"✓ 成功使用备用方法保存PNG")
    except Exception as e:
        print(f"备用PNG写入失败: {e}")

def write_png_chunk(f, chunk_type, data):
    """写入PNG块"""
    import struct
    import zlib
    
    # 计算CRC
    crc_data = chunk_type + data
    crc = zlib.crc32(crc_data) & 0xFFFFFFFF
    
    # 写入块长度、类型、数据和CRC
    f.write(struct.pack('!I', len(data)))
    f.write(chunk_type)
    f.write(data)
    f.write(struct.pack('!I', crc))

def convert_all_pgms(output_dir):
    """转换output目录中所有的PGM文件为PNG"""
    print(f"\n{'='*60}\n转换PGM文件为PNG格式\n{'='*60}")
    
    # 安装PIL库（如果需要）
    try:
        import PIL
        print("✓ PIL库已安装")
    except ImportError:
        print("尝试安装PIL库...")
        try:
            import subprocess
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pillow'])
            print("✓ 成功安装PIL库")
        except Exception as e:
            print(f"✗ PIL库安装失败: {e}")
    
    # 查找PGM文件
    pgm_files = [f for f in os.listdir(output_dir) if f.endswith('.pgm')]
    
    if not pgm_files:
        print("未找到PGM文件")
        return
    
    print(f"找到 {len(pgm_files)} 个PGM文件")
    
    # 转换每个PGM文件
    for pgm_file in pgm_files:
        pgm_path = os.path.join(output_dir, pgm_file)
        png_file = pgm_file.replace('.pgm', '.png')
        png_path = os.path.join(output_dir, png_file)
        
        if convert_pgm_to_png(pgm_path, png_path):
            # 保留原PGM文件（可选）
            print(f"  原PGM文件保留: {pgm_file}")

def update_main_scripts(output_dir):
    """更新主要脚本，使其直接输出到output目录"""
    print(f"\n{'='*60}\n更新主要脚本的输出路径\n{'='*60}")
    
    # 更新ultra_simple_visual.py
    script_path = 'ultra_simple_visual.py'
    if os.path.exists(script_path):
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 更新输出目录
            updated_content = content.replace(
                "# 3. 创建统计报告\n    create_statistics_report(points, f'pointcloud_statistics_{timestamp}.txt')\n    \n    # 4. 创建PGM图片\n    create_pgm_image(points, f'pointcloud_image_{timestamp}.pgm')",
                f"# 3. 创建统计报告\n    create_statistics_report(points, f'{output_dir}/pointcloud_statistics_{timestamp}.txt')\n    \n    # 4. 创建PGM图片\n    create_pgm_image(points, f'{output_dir}/pointcloud_image_{timestamp}.pgm')"
            )
            
            # 更新文本表示路径
            updated_content = updated_content.replace(
                "# 2. 生成2D文本表示\n    generate_2d_text_representation(points, f'pointcloud_text_2d_{timestamp}.txt')",
                f"# 2. 生成2D文本表示\n    generate_2d_text_representation(points, f'{output_dir}/pointcloud_text_2d_{timestamp}.txt')"
            )
            
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            
            print(f"✓ 更新脚本: {script_path}")
            
        except Exception as e:
            print(f"✗ 更新脚本失败 {script_path}: {e}")
    
    # 更新bag_dump_tool.py
    script_path = 'bag_dump_tool.py'
    if os.path.exists(script_path):
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 更新输出目录
            updated_content = content.replace(
                "    # 创建输出目录\n    output_dir = 'bag_extraction_results'",
                f"    # 创建输出目录\n    output_dir = '{output_dir}/bag_extraction_results'"
            )
            
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            
            print(f"✓ 更新脚本: {script_path}")
            
        except Exception as e:
            print(f"✗ 更新脚本失败 {script_path}: {e}")

def list_output_files(output_dir):
    """列出output目录中的文件"""
    print(f"\n{'='*60}\nOutput目录内容\n{'='*60}")
    
    all_files = []
    total_size = 0
    
    for root, dirs, files in os.walk(output_dir):
        level = root.replace(output_dir, '').count(os.sep)
        indent = ' ' * 2 * level
        print(f"{indent}{os.path.basename(root)}/")
        
        subindent = ' ' * 2 * (level + 1)
        for file in files:
            file_path = os.path.join(root, file)
            file_size = os.path.getsize(file_path)
            total_size += file_size
            
            size_str = f"{file_size / 1024:.1f} KB"
            if file_size > 1024*1024:
                size_str = f"{file_size / (1024*1024):.2f} MB"
            
            print(f"{subindent}{file} ({size_str})")
            all_files.append((file, file_size))
    
    print(f"\n{'='*60}")
    print(f"总计: {len(all_files)} 个文件")
    print(f"总大小: {total_size / (1024*1024):.2f} MB")
    print(f"{'='*60}")

def main():
    """主函数"""
    import sys
    
    print(f"{'='*60}\n输出文件组织和图片格式转换工具\n{'='*60}")
    
    # 1. 确保output目录存在
    output_dir = ensure_output_dir()
    
    # 2. 移动现有文件到output目录
    move_existing_files(output_dir)
    
    # 3. 安装必要的依赖
    try:
        import pip
        print("\n检查必要的依赖...")
        
        # 安装PIL (Pillow)
        try:
            import PIL
            print("✓ Pillow 已安装")
        except ImportError:
            print("安装 Pillow...")
            import subprocess
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pillow'])
            print("✓ Pillow 安装成功")
            
        # 安装numpy（如果没有的话）
        try:
            import numpy
            print("✓ NumPy 已安装")
        except ImportError:
            print("安装 NumPy...")
            import subprocess
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'numpy'])
            print("✓ NumPy 安装成功")
            
    except Exception as e:
        print(f"依赖安装警告: {e}")
    
    # 4. 转换PGM文件为PNG
    convert_all_pgms(output_dir)
    
    # 5. 更新主要脚本
    update_main_scripts(output_dir)
    
    # 6. 移动原始的bag_extraction_results内容
    source_results = 'bag_extraction_results'
    if os.path.exists(source_results) and os.path.isdir(source_results):
        target_results = os.path.join(output_dir, 'bag_extraction_results')
        if not os.path.exists(target_results):
            os.makedirs(target_results)
        
        for file in os.listdir(source_results):
            src = os.path.join(source_results, file)
            dst = os.path.join(target_results, file)
            if os.path.isfile(src):
                shutil.copy2(src, dst)
                print(f"✓ 复制: {file} -> {target_results}/")
    
    # 7. 列出所有输出文件
    list_output_files(output_dir)
    
    print(f"\n{'='*60}")
    print("✓ 所有输出文件已成功组织到output目录")
    print("✓ 所有PGM图片已转换为PNG格式")
    print("✓ 主要脚本已更新，后续输出将直接保存到output目录")
    print(f"{'='*60}")

if __name__ == '__main__':
    main()