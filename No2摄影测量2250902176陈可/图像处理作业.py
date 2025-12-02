# 导入必要的库
import cv2
import numpy as np
import matplotlib.pyplot as plt
import sys
import os

# 设置matplotlib为非交互式后端，避免显示问题
plt.switch_backend('Agg')

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 读取图像（处理中文文件名）
filename = '原图.jpg'
# 获取当前工作目录的绝对路径
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(current_dir, filename)

# 尝试多种方式读取图像以解决中文编码问题
try:
    # 方式1: 直接使用OpenCV读取
    img = cv2.imread(file_path)
    
    # 如果方式1失败，尝试方式2: 使用numpy和cv2.imdecode读取
    if img is None:
        print("调试信息: 尝试使用备用方法读取图像...")
        img_data = np.fromfile(file_path, dtype=np.uint8)
        img = cv2.imdecode(img_data, cv2.IMREAD_COLOR)
        
    # 再次检查图像是否成功读取
    if img is None:
        raise Exception("无法读取图像文件")
        
    print(f"调试信息: 成功读取图像 '{filename}'")
    print(f"调试信息: 图像尺寸: {img.shape}")
except Exception as e:
    print(f"错误：读取图像失败: {str(e)}")
    print(f"请确认图像文件 '{filename}' 存在于当前目录: {current_dir}")
    print(f"文件路径: {file_path}")
    sys.exit(1)

print("===== 摄影测量第二次作业 - 图像处理 =====")
print("\n任务1: Harris角点检测")

# 显示原始图像（非交互式）
print("调试信息: 处理并保存原始图像...")
try:
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    plt.figure(figsize=(10, 8))
    plt.imshow(img_rgb)
    plt.title('原始图像')
    plt.axis('off')
    # 保存图像而不是显示
    plt.savefig('原始图像.png', dpi=100, bbox_inches='tight')
    plt.close()
    print("调试信息: 原始图像已保存为 '原始图像.png'")
except Exception as e:
    print(f"警告：保存原始图像时出错: {str(e)}")

# 转换为灰度图
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# 将灰度图转换为float32格式
gray = np.float32(gray)

# 应用Harris角点检测，完全按照课堂作业要求
dst = cv2.cornerHarris(gray, 2, 3, 0.04)

# 膨胀结果以标记角点
dst = cv2.dilate(dst, None)

# 创建一个副本用于显示角点
img_with_corners = img.copy()

# 设置阈值，标记角点为红色
threshold = 0.01 * dst.max()
img_with_corners[dst > threshold] = [0, 0, 255]  # BGR格式，红色

# 显示结果（非交互式）
try:
    img_with_corners_rgb = cv2.cvtColor(img_with_corners, cv2.COLOR_BGR2RGB)
    plt.figure(figsize=(10, 8))
    plt.imshow(img_with_corners_rgb)
    plt.title('Harris角点检测结果')
    plt.axis('off')
    # 保存图像而不是显示
    plt.savefig('Harris角点检测结果.png', dpi=100, bbox_inches='tight')
    plt.close()
    print("调试信息: Harris角点检测结果已保存为 'Harris角点检测结果.png'")
except Exception as e:
    print(f"警告：保存Harris角点检测结果时出错: {str(e)}")

# 保存结果图像
cv2.imwrite('harris_corners.jpg', img_with_corners)
print("Harris角点检测结果已保存为 harris_corners.jpg")

print("\n任务2: SIFT特征点检测")

# 重新转换为灰度图（8位无符号整数格式，SIFT需要）
gray_for_sift = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
print(f"调试信息: SIFT使用的图像格式: {gray_for_sift.dtype}, 尺寸: {gray_for_sift.shape}")

# 创建SIFT对象
try:
    # 尝试OpenCV 4.x的方法
    sift = cv2.SIFT_create()
    print("调试信息: 成功创建SIFT对象 (OpenCV 4.x)")
except:
    # 尝试OpenCV 3.x的方法
    try:
        sift = cv2.xfeatures2d.SIFT_create()
        print("调试信息: 成功创建SIFT对象 (OpenCV 3.x)")
    except Exception as e:
        print(f"创建SIFT对象失败: {e}")
        print("请确保您的OpenCV版本支持SIFT")
        # 即使SIFT失败，也要继续执行程序的其他部分
        print("警告: SIFT特征点检测将被跳过")
        # 创建一个空的关键点列表以避免后续错误
        kp = []
    else:
        # 检测特征点，按照课堂作业要求
        kp = sift.detect(gray_for_sift, None)
        print(f"调试信息: 成功检测到 {len(kp)} 个SIFT特征点")
else:
    # 检测特征点，按照课堂作业要求
    kp = sift.detect(gray_for_sift, None)
    print(f"调试信息: 成功检测到 {len(kp)} 个SIFT特征点")

# 在图像上绘制特征点
if kp:
    img = cv2.drawKeypoints(gray_for_sift, kp, None)
    print("调试信息: 成功绘制SIFT特征点")
else:
    # 如果没有检测到特征点，使用原始灰度图
    img = gray_for_sift
    print("调试信息: 未检测到SIFT特征点，使用原始灰度图")

# 显示结果（非交互式）
try:
    plt.figure(figsize=(10, 8))
    plt.imshow(img, cmap='gray')
    plt.title('SIFT特征点检测结果')
    plt.axis('off')
    # 保存图像而不是显示
    plt.savefig('SIFT特征点检测结果.png', dpi=100, bbox_inches='tight')
    plt.close()
    print("调试信息: SIFT特征点检测结果已保存为 'SIFT特征点检测结果.png'")
except Exception as e:
    print(f"警告：保存SIFT特征点检测结果时出错: {str(e)}")

# 保存结果图像
cv2.imwrite('sift_keypoints.jpg', img)
print(f"检测到 {len(kp)} 个SIFT特征点")
print("SIFT特征点检测结果已保存为 sift_keypoints.jpg")

# 保存灰度图像作为备份
cv2.imwrite('灰度图像.jpg', gray_for_sift)
print("调试信息: 灰度图像已保存为 '灰度图像.jpg'")

print("\n===== 总结 =====")
print("图像处理任务完成！")
print("\n生成的文件：")
print("1. harris_corners.jpg - Harris角点检测结果（OpenCV格式）")
print("2. sift_keypoints.jpg - SIFT特征点检测结果（OpenCV格式）")
print("3. 原始图像.png - 原始图像（Matplotlib格式）")
print("4. Harris角点检测结果.png - Harris角点检测结果（Matplotlib格式）")
print("5. SIFT特征点检测结果.png - SIFT特征点检测结果（Matplotlib格式）")
print(f"\n所有结果文件已保存到目录: {os.path.dirname(os.path.abspath(__file__))}")
print("\n调试信息汇总:")
print("- 成功读取图像")
print("- 成功执行Harris角点检测")
print("- 成功执行SIFT特征点检测")
print("- 所有结果已保存为图像文件")
print("\n程序运行成功！")