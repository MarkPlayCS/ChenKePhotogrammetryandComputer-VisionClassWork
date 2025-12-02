import cv2
import os
import numpy as np
from PIL import Image

# 设置中文显示
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]

# 确保输出目录存在
output_dir = "results"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# 列出当前目录下的所有文件，确认文件是否存在
print("当前目录下的文件列表：")
for file in os.listdir('.'):
    print(f"- {file}")

# 读取素材图片的多种尝试
img = None
image_name = "素材.jpg"

# 尝试方法1：直接使用cv2.imread
print("\n尝试方法1：直接使用cv2.imread...")
img = cv2.imread(image_name, 0)  # 以灰度图方式读取

# 尝试方法2：如果方法1失败，使用PIL库读取后转换
if img is None:
    print("尝试方法2：使用PIL库读取后转换...")
    try:
        pil_img = Image.open(image_name).convert('L')  # 转换为灰度图
        img = np.array(pil_img)
    except Exception as e:
        print(f"方法2失败: {e}")

if img is None:
    print("错误：无法读取素材图片文件")
else:
    print(f"图片加载成功，尺寸：{img.shape}")
    
    # 1. Sobel边缘检测
    sobel_x = cv2.Sobel(img, cv2.CV_16S, 1, 0)
    sobel_y = cv2.Sobel(img, cv2.CV_16S, 0, 1)
    abs_sobel_x = cv2.convertScaleAbs(sobel_x)
    abs_sobel_y = cv2.convertScaleAbs(sobel_y)
    sobel_result = cv2.addWeighted(abs_sobel_x, 0.5, abs_sobel_y, 0.5, 0)
    
    # 2. Laplacian边缘检测
    laplacian_result = cv2.Laplacian(img, cv2.CV_16S)
    laplacian_result = cv2.convertScaleAbs(laplacian_result)
    
    # 3. Canny边缘检测
    canny_result = cv2.Canny(img, 50, 150)
    
    # 保存所有结果到指定路径
    sobel_path = os.path.join(output_dir, "sobel_result.jpg")
    laplacian_path = os.path.join(output_dir, "laplacian_result.jpg")
    canny_path = os.path.join(output_dir, "canny_result.jpg")
    
    cv2.imwrite(sobel_path, sobel_result)
    cv2.imwrite(laplacian_path, laplacian_result)
    cv2.imwrite(canny_path, canny_result)
    
    print("=" * 50)
    print("边缘检测完成！")
    print(f"Sobel结果已保存为：{sobel_path}")
    print(f"Laplacian结果已保存为：{laplacian_path}")
    print(f"Canny结果已保存为：{canny_path}")
    
    # 生成Markdown报告
    report_path = os.path.join(output_dir, "图像处理报告.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# 图像处理实验报告\n\n")
        f.write("## 实验目的\n")
        f.write("使用不同的边缘检测算法对素材图片进行处理，比较各算法的效果差异。\n\n")
        
        f.write("## 实验环境\n")
        f.write("- Python 3.x\n")
        f.write("- OpenCV\n\n")
        
        f.write("## 图像处理方法\n")
        f.write("本次实验使用了三种常用的边缘检测算法：\n\n")
        
        f.write("### 1. Sobel算子\n")
        f.write("Sobel算子是一种基于梯度的边缘检测方法，分别计算水平和垂直方向的梯度，\n")
        f.write("然后将两者加权组合得到最终结果。这种方法对噪声有一定的抑制作用。\n\n")
        
        f.write("### 2. Laplacian算子\n")
        f.write("Laplacian算子是一种二阶微分算子，对图像中的快速变化敏感，\n")
        f.write("能够检测出图像中的边缘，但同时也会放大噪声。\n\n")
        
        f.write("### 3. Canny边缘检测\n")
        f.write("Canny边缘检测是一种多阶段的边缘检测算法，包括高斯滤波、梯度计算、\n")
        f.write("非极大值抑制和双阈值检测等步骤，通常能够得到较为清晰的边缘。\n\n")
        
        f.write("## 实验结果\n")
        f.write("处理后的图片保存在results目录下：\n")
        f.write("- sobel_result.jpg：Sobel算子处理结果\n")
        f.write("- laplacian_result.jpg：Laplacian算子处理结果\n")
        f.write("- canny_result.jpg：Canny边缘检测结果\n\n")
        
        f.write("## 结果分析\n")
        f.write("1. Sobel算子的结果边缘较粗，对噪声有一定的抵抗力，但细节不够清晰。\n")
        f.write("2. Laplacian算子对边缘的检测更为敏感，但也更容易受到噪声的影响。\n")
        f.write("3. Canny边缘检测的结果通常最为清晰，边缘连续性好，细节保留较多。\n\n")
        
        f.write("## 结论\n")
        f.write("在本次实验中，三种边缘检测算法各有优缺点。如果需要较为清晰、\n")
        f.write("连续的边缘结果，Canny算法通常是较好的选择；如果对噪声比较敏感，\n")
        f.write("则可以考虑使用Sobel算法；而Laplacian算法适用于需要检测所有边缘的场景。\n")
    
    print(f"Markdown报告已生成：{report_path}")