#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
运行备份脚本 - 用于执行高斯泼溅训练并保存结果

该脚本会：
1. 导入并执行gs.py中的训练代码
2. 自动保存训练结果到带时间戳的文件夹
3. 禁用图形显示，适合在后台运行
"""

import os
import sys
import importlib.util

def run_backup():
    """运行备份训练任务"""
    print("=== 运行备份训练 ===")
    
    # 检查gs.py是否存在，如果不存在则转换
    if not os.path.exists('gs.py'):
        if os.path.exists('gs.ipynb'):
            print("检测到gs.ipynb，正在转换为Python文件...")
            import subprocess
            subprocess.run([sys.executable, '-m', 'jupyter', 'nbconvert', '--to', 'python', 'gs.ipynb'])
        else:
            print("错误：未找到gs.ipynb或gs.py文件！")
            return False
    
    try:
        # 动态导入gs模块
        spec = importlib.util.spec_from_file_location("gs", "gs.py")
        gs = importlib.util.module_from_spec(spec)
        sys.modules["gs"] = gs
        spec.loader.exec_module(gs)
        
        # 运行训练，禁用图形显示，启用结果保存
        gs.main(show_plots=False, save_results=True)
        
        print("\n=== 备份训练完成 ===")
        return True
        
    except Exception as e:
        print(f"\n错误：训练过程中发生异常 - {e}")
        return False
    finally:
        # 清理临时文件
        if os.path.exists('gs.py'):
            os.remove('gs.py')
        if os.path.exists('gs.pyc'):
            os.remove('gs.pyc')

def list_backups():
    """列出所有备份结果文件夹"""
    print("\n=== 备份结果列表 ===")
    
    # 获取当前目录下所有以output_results_开头的文件夹
    backups = [d for d in os.listdir('.') if os.path.isdir(d) and d.startswith('output_results_')]
    
    if not backups:
        print("没有找到备份结果文件夹")
        return
    
    # 按时间戳排序（最新的在前）
    backups.sort(reverse=True)
    
    for i, backup in enumerate(backups):
        print(f"{i+1}. {backup}")
        
        # 显示文件夹内容
        contents = os.listdir(backup)
        if contents:
            for item in contents:
                print(f"   └── {item}")

if __name__ == "__main__":
    # 运行备份训练
    success = run_backup()
    
    # 列出所有备份
    list_backups()
    
    if success:
        sys.exit(0)
    else:
        sys.exit(1)