import os
import sys
import numpy as np
import time

# 打印状态
def print_status(message):
    print(f"[{time.strftime('%H:%M:%S')}] {message}")

# 从COLMAP重建文件中加载点云（纯文本版）
def load_colmap_points3D(points3D_file):
    points = []
    
    try:
        with open(points3D_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    parts = line.split()
                    if len(parts) >= 7:
                        # POINT3D_ID, X, Y, Z, R, G, B, ...
                        x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                        points.append([x, y, z])
    except Exception as e:
        print_status(f"加载点云错误: {e}")
    
    return points

# 从COLMAP重建文件中加载相机（纯文本版）
def load_colmap_cameras(cameras_file):
    cameras = []
    
    try:
        with open(cameras_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    parts = line.split()
                    if len(parts) >= 5:
                        # CAMERA_ID, MODEL, WIDTH, HEIGHT, PARAMS[]
                        camera_info = {
                            'id': int(parts[0]),
                            'model': parts[1],
                            'width': int(parts[2]),
                            'height': int(parts[3])
                        }
                        cameras.append(camera_info)
    except Exception as e:
        print_status(f"加载相机错误: {e}")
    
    return cameras

# 从COLMAP重建文件中加载图像（纯文本版）
def load_colmap_images(images_file):
    images = []
    
    try:
        with open(images_file, 'r') as f:
            lines = f.readlines()
            i = 0
            while i < len(lines):
                line = lines[i].strip()
                if line and not line.startswith('#'):
                    parts = line.split()
                    if len(parts) >= 9:
                        # IMAGE_ID, QW, QX, QY, QZ, TX, TY, TZ, CAMERA_ID, NAME
                        image_info = {
                            'id': int(parts[0]),
                            'name': parts[9],
                            'camera_id': int(parts[8]),
                            'pose': {
                                'qw': float(parts[1]),
                                'qx': float(parts[2]),
                                'qy': float(parts[3]),
                                'qz': float(parts[4]),
                                'tx': float(parts[5]),
                                'ty': float(parts[6]),
                                'tz': float(parts[7])
                            }
                        }
                        images.append(image_info)
                        i += 2  # 跳过下一行（包含2D点信息）
                        continue
                i += 1
    except Exception as e:
        print_status(f"加载图像错误: {e}")
    
    return images

# 创建详细的重建报告
def create_detailed_report(cameras, images, points, output_dir):
    print_status("创建详细重建报告...")
    
    report_file = os.path.join(output_dir, "detailed_report.txt")
    
    try:
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("# COLMAP 3D重建详细报告\n")
            f.write("=" * 60 + "\n\n")
            
            # 报告标题和时间
            f.write(f"报告生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"报告生成工具: COLMAP重建报告生成器\n")
            f.write("\n")
            
            # 重建统计摘要
            f.write("## 1. 重建统计摘要\n")
            f.write("-" * 40 + "\n")
            f.write(f"3D点数量: {len(points):>30}\n")
            f.write(f"相机数量: {len(cameras):>30}\n")
            f.write(f"图像数量: {len(images):>30}\n")
            f.write("\n")
            
            # 相机详细信息
            f.write("## 2. 相机详细信息\n")
            f.write("-" * 40 + "\n")
            for cam in cameras:
                f.write(f"相机ID: {cam['id']}\n")
                f.write(f"  模型: {cam['model']}\n")
                f.write(f"  分辨率: {cam['width']} × {cam['height']}\n")
                f.write("\n")
            
            # 图像详细信息
            f.write("## 3. 图像详细信息\n")
            f.write("-" * 40 + "\n")
            for img in images:
                f.write(f"图像ID: {img['id']}\n")
                f.write(f"  文件名: {img['name']}\n")
                f.write(f"  相机ID: {img['camera_id']}\n")
                f.write(f"  位姿参数:\n")
                f.write(f"    四元数: qw={img['pose']['qw']:.6f}, qx={img['pose']['qx']:.6f}, qy={img['pose']['qy']:.6f}, qz={img['pose']['qz']:.6f}\n")
                f.write(f"    平移向量: tx={img['pose']['tx']:.6f}, ty={img['pose']['ty']:.6f}, tz={img['pose']['tz']:.6f}\n")
                f.write("\n")
            
            # 3D点详细信息
            f.write("## 4. 3D点详细信息\n")
            f.write("-" * 40 + "\n")
            if points:
                f.write("点ID  |       X坐标       |       Y坐标       |       Z坐标       \n")
                f.write("-" * 70 + "\n")
                for i, (x, y, z) in enumerate(points):
                    f.write(f"P{i+1:2d}  | {x:18.6f} | {y:18.6f} | {z:18.6f}\n")
            else:
                f.write("没有找到3D点数据\n")
            f.write("\n")
            
            # 重建质量分析
            f.write("## 5. 重建质量分析\n")
            f.write("-" * 40 + "\n")
            
            # 点云密度分析
            if len(points) > 0:
                points_array = np.array(points)
                x_range = points_array[:, 0].max() - points_array[:, 0].min()
                y_range = points_array[:, 1].max() - points_array[:, 1].min()
                z_range = points_array[:, 2].max() - points_array[:, 2].min()
                
                f.write(f"点云范围:\n")
                f.write(f"  X轴范围: {points_array[:, 0].min():.6f} 到 {points_array[:, 0].max():.6f} (跨度: {x_range:.6f})\n")
                f.write(f"  Y轴范围: {points_array[:, 1].min():.6f} 到 {points_array[:, 1].max():.6f} (跨度: {y_range:.6f})\n")
                f.write(f"  Z轴范围: {points_array[:, 2].min():.6f} 到 {points_array[:, 2].max():.6f} (跨度: {z_range:.6f})\n")
                f.write("\n")
            
            # 重建状态评估
            f.write("## 6. 重建状态评估\n")
            f.write("-" * 40 + "\n")
            
            if len(points) > 0:
                f.write("✓ 重建成功完成！\n")
                f.write("\n")
                f.write("重建状态分析:\n")
                f.write("- COLMAP成功创建了稀疏重建模型\n")
                f.write("- 重建文件结构完整\n")
                f.write("- 包含相机参数、图像位姿和3D点信息\n")
                
                if len(points) < 10:
                    f.write("\n")
                    f.write("注意事项:\n")
                    f.write("- 3D点数量较少（<10个），可能影响重建质量\n")
                    f.write("- 建议检查图像质量和特征匹配参数\n")
                    f.write("- 考虑使用更多图像或调整COLMAP参数\n")
            else:
                f.write("⚠ 重建存在问题！\n")
                f.write("\n")
                f.write("问题分析:\n")
                f.write("- 未找到有效的3D点数据\n")
                f.write("- 可能是特征匹配失败或重建参数设置不当\n")
                f.write("- 建议检查图像间的重叠度和特征提取参数\n")
            
            f.write("\n")
            
            # 文件位置信息
            f.write("## 7. 重建文件位置\n")
            f.write("-" * 40 + "\n")
            f.write("稀疏重建文件位置:\n")
            f.write("  - sparse/0/points3D.txt  # 3D点数据\n")
            f.write("  - sparse/0/cameras.txt   # 相机参数\n")
            f.write("  - sparse/0/images.txt    # 图像和位姿信息\n")
            f.write("\n")
            
            f.write("报告文件位置:\n")
            f.write(f"  - {report_file}          # 详细重建报告\n")
            f.write(f"  - {os.path.join(output_dir, 'summary_report.txt')}  # 重建摘要\n")
            f.write(f"  - {os.path.join(output_dir, 'point_cloud_data.txt')}  # 3D点云数据\n")
            f.write("\n")
            
            # 重建建议
            f.write("## 8. 重建建议\n")
            f.write("-" * 40 + "\n")
            f.write("为了提高重建质量，建议:\n")
            f.write("1. 使用更多具有良好重叠度的图像\n")
            f.write("2. 确保图像质量良好，避免模糊或曝光不当\n")
            f.write("3. 调整COLMAP特征提取和匹配参数\n")
            f.write("4. 考虑使用高分辨率图像以提取更多特征点\n")
            f.write("5. 增加图像间的重叠度（建议60%以上）\n")
            f.write("\n")
            
            # 报告结尾
            f.write("=" * 60 + "\n")
            f.write("报告结束\n")
            f.write(f"生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
        print_status(f"详细重建报告已保存到: {report_file}")
        return report_file
    except Exception as e:
        print_status(f"创建详细报告错误: {e}")
        return None

# 创建重建摘要报告
def create_summary_report(cameras, images, points, output_dir):
    print_status("创建重建摘要报告...")
    
    summary_file = os.path.join(output_dir, "summary_report.txt")
    
    try:
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("# COLMAP 3D重建摘要\n")
            f.write("=" * 50 + "\n\n")
            
            f.write(f"生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("\n")
            
            # 基本统计
            f.write("## 基本统计\n")
            f.write(f"3D点数量: {len(points)}\n")
            f.write(f"相机数量: {len(cameras)}\n")
            f.write(f"图像数量: {len(images)}\n")
            f.write("\n")
            
            # 图像列表
            f.write("## 图像列表\n")
            for i, img in enumerate(images):
                f.write(f"{i+1:2d}. {img['name']} (相机ID: {img['camera_id']})\n")
            f.write("\n")
            
            # 3D点列表
            f.write("## 3D点列表\n")
            for i, (x, y, z) in enumerate(points):
                f.write(f"点 {i+1:2d}: X={x:8.3f}, Y={y:8.3f}, Z={z:8.3f}\n")
            if not points:
                f.write("- 没有找到3D点\n")
            f.write("\n")
            
            # 重建状态
            f.write("## 重建状态\n")
            if len(points) > 0:
                f.write("✓ 重建成功完成！\n")
                if len(points) < 10:
                    f.write("⚠ 3D点数量较少，可能影响重建质量\n")
            else:
                f.write("⚠ 重建存在问题，未找到3D点\n")
            f.write("\n")
            
            # 文件信息
            f.write("## 相关文件\n")
            f.write("- sparse/0/points3D.txt  # 3D点数据\n")
            f.write("- sparse/0/cameras.txt   # 相机参数\n")
            f.write("- sparse/0/images.txt    # 图像信息\n")
            f.write("- output/detailed_report.txt  # 详细报告\n")
            f.write("- output/point_cloud_data.txt  # 3D点云数据\n")
    
        print_status(f"重建摘要报告已保存到: {summary_file}")
        return summary_file
    except Exception as e:
        print_status(f"创建摘要报告错误: {e}")
        return None

# 导出3D点云数据
def export_point_cloud_data(points, output_dir):
    print_status("导出3D点云数据...")
    
    point_cloud_file = os.path.join(output_dir, "point_cloud_data.txt")
    
    try:
        with open(point_cloud_file, 'w') as f:
            f.write("# 3D点云数据\n")
            f.write("# 格式: X Y Z\n")
            f.write(f"# 点数量: {len(points)}\n")
            f.write(f"# 导出时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("\n")
            
            for i, (x, y, z) in enumerate(points):
                f.write(f"{x:.6f} {y:.6f} {z:.6f}\n")
    
        print_status(f"3D点云数据已导出到: {point_cloud_file}")
        return point_cloud_file
    except Exception as e:
        print_status(f"导出点云数据错误: {e}")
        return None

# 创建HTML报告（简化版，无复杂样式）
def create_simple_html_report(cameras, images, points, output_dir):
    print_status("创建HTML报告...")
    
    html_file = os.path.join(output_dir, "report.html")
    
    try:
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write("<!DOCTYPE html>\n")
            f.write("<html lang=\"zh-CN\">\n")
            f.write("<head>\n")
            f.write("    <meta charset=\"UTF-8\">\n")
            f.write("    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n")
            f.write("    <title>COLMAP重建报告</title>\n")
            f.write("</head>\n")
            f.write("<body>\n")
            f.write("    <h1>COLMAP 3D重建报告</h1>\n")
            f.write("    <p>生成时间: " + time.strftime('%Y-%m-%d %H:%M:%S') + "</p>\n")
            f.write("    \n")
            f.write("    <h2>基本统计</h2>\n")
            f.write("    <ul>\n")
            f.write(f"        <li>3D点数量: {len(points)}</li>\n")
            f.write(f"        <li>相机数量: {len(cameras)}</li>\n")
            f.write(f"        <li>图像数量: {len(images)}</li>\n")
            f.write("    </ul>\n")
            f.write("    \n")
            f.write("    <h2>3D点列表</h2>\n")
            f.write("    <table border=\"1\" cellpadding=\"5\">\n")
            f.write("        <tr><th>点ID</th><th>X</th><th>Y</th><th>Z</th></tr>\n")
            
            for i, (x, y, z) in enumerate(points):
                f.write(f"        <tr><td>P{i+1}</td><td>{x:.6f}</td><td>{y:.6f}</td><td>{z:.6f}</td></tr>\n")
            
            f.write("    </table>\n")
            f.write("    \n")
            f.write("    <h2>图像列表</h2>\n")
            f.write("    <ul>\n")
            
            for img in images:
                f.write(f"        <li>{img['name']} (相机ID: {img['camera_id']})</li>\n")
            
            f.write("    </ul>\n")
            f.write("    \n")
            f.write("    <h2>重建状态</h2>\n")
            
            if len(points) > 0:
                f.write("    <p style=\"color: green;\">✓ 重建成功完成！</p>\n")
                if len(points) < 10:
                    f.write("    <p style=\"color: orange;\">⚠ 3D点数量较少，可能影响重建质量</p>\n")
            else:
                f.write("    <p style=\"color: red;\">⚠ 重建存在问题，未找到3D点</p>\n")
            
            f.write("    \n")
            f.write("    <h2>相关文件</h2>\n")
            f.write("    <ul>\n")
            f.write("        <li><a href=\"detailed_report.txt\">详细报告</a></li>\n")
            f.write("        <li><a href=\"summary_report.txt\">重建摘要</a></li>\n")
            f.write("        <li><a href=\"point_cloud_data.txt\">3D点云数据</a></li>\n")
            f.write("    </ul>\n")
            f.write("</body>\n")
            f.write("</html>\n")
    
        print_status(f"HTML报告已保存到: {html_file}")
        return html_file
    except Exception as e:
        print_status(f"创建HTML报告错误: {e}")
        return None

# 主程序
def main():
    print("=== COLMAP重建报告生成器 ===")
    print("纯文本版报告生成工具，避免绘图依赖\n")
    
    # 文件路径
    SPARSE_DIR = "sparse/0"
    OUTPUT_DIR = "output"
    
    # 重建文件
    POINTS3D_FILE = os.path.join(SPARSE_DIR, "points3D.txt")
    CAMERAS_FILE = os.path.join(SPARSE_DIR, "cameras.txt")
    IMAGES_FILE = os.path.join(SPARSE_DIR, "images.txt")
    
    # 确保输出目录存在
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    try:
        # 1. 检查重建文件是否存在
        print_status("\n1. 检查重建文件...")
        
        files_exist = {
            'points3D.txt': os.path.exists(POINTS3D_FILE),
            'cameras.txt': os.path.exists(CAMERAS_FILE),
            'images.txt': os.path.exists(IMAGES_FILE)
        }
        
        print_status(f"文件检查结果: {files_exist}")
        
        if not all(files_exist.values()):
            print_status("错误: 缺少必要的重建文件！")
            print_status("请确保COLMAP重建已完成，且sparse/0目录存在")
            return 1
        
        # 2. 加载重建数据
        print_status("\n2. 加载重建数据...")
        
        # 加载点云
        points = load_colmap_points3D(POINTS3D_FILE)
        print_status(f"加载了 {len(points)} 个3D点")
        
        # 加载相机
        cameras = load_colmap_cameras(CAMERAS_FILE)
        print_status(f"加载了 {len(cameras)} 个相机")
        
        # 加载图像
        images = load_colmap_images(IMAGES_FILE)
        print_status(f"加载了 {len(images)} 张图像")
        
        # 3. 生成报告
        print_status("\n3. 生成重建报告...")
        
        # 创建详细报告
        detailed_report = create_detailed_report(cameras, images, points, OUTPUT_DIR)
        
        # 创建摘要报告
        summary_report = create_summary_report(cameras, images, points, OUTPUT_DIR)
        
        # 导出点云数据
        point_cloud_data = export_point_cloud_data(points, OUTPUT_DIR)
        
        # 创建HTML报告
        html_report = create_simple_html_report(cameras, images, points, OUTPUT_DIR)
        
        # 4. 显示完成信息
        print_status("\n4. 报告生成完成！")
        print_status("=" * 60)
        print_status("\n生成的报告文件：")
        print_status(f"1. 详细报告: {detailed_report}")
        print_status(f"2. 重建摘要: {summary_report}")
        print_status(f"3. 点云数据: {point_cloud_data}")
        print_status(f"4. HTML报告: {html_report}")
        
        print_status("\n" + "=" * 60)
        print_status("重建报告生成完成！")
        print_status("请查看 output 目录获取所有报告文件。")
        print_status("可以直接打开 report.html 在浏览器中查看报告。")
        
        return 0
        
    except Exception as e:
        print_status(f"错误: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
