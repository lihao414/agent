#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
演示脚本 - 展示如何使用截图工具的各种功能
"""

import time
import sys
import os
from face import ScreenshotSender

def demo_basic_usage():
    """演示基本用法"""
    print("🎯 演示1: 基本截图功能")
    print("-" * 40)
    
    # 创建截图发送器
    sender = ScreenshotSender(
        server_url="http://localhost:8080/upload",
        save_local=True,
        local_dir="demo_screenshots"
    )
    
    print("📸 正在进行全屏截图...")
    success = sender.screenshot_and_send()
    
    if success:
        print("✅ 截图成功！")
    else:
        print("❌ 截图失败！")
    
    time.sleep(2)

def demo_region_screenshot():
    """演示区域截图"""
    print("\n🎯 演示2: 区域截图功能")
    print("-" * 40)
    
    sender = ScreenshotSender(
        server_url="http://localhost:8080/upload",
        save_local=True,
        local_dir="demo_screenshots"
    )
    
    # 截取屏幕中央区域 (假设屏幕是1920x1080)
    region = (480, 270, 960, 540)  # 中央960x540区域
    
    print(f"📐 正在截取区域: {region}")
    success = sender.screenshot_and_send(region=region)
    
    if success:
        print("✅ 区域截图成功！")
    else:
        print("❌ 区域截图失败！")
    
    time.sleep(2)

def demo_continuous_screenshot():
    """演示连续截图"""
    print("\n🎯 演示3: 连续截图功能")
    print("-" * 40)
    
    sender = ScreenshotSender(
        server_url="http://localhost:8080/upload",
        save_local=True,
        local_dir="demo_screenshots"
    )
    
    print("🔄 开始连续截图 (3次，间隔2秒)")
    print("按 Ctrl+C 可以提前停止")
    
    try:
        sender.continuous_screenshot(interval=2, count=3)
        print("✅ 连续截图完成！")
    except KeyboardInterrupt:
        print("\n⏹️ 用户中断了连续截图")

def demo_with_metadata():
    """演示带元数据的截图"""
    print("\n🎯 演示4: 带元数据的截图")
    print("-" * 40)
    
    sender = ScreenshotSender(
        server_url="http://localhost:8080/upload",
        save_local=True,
        local_dir="demo_screenshots"
    )
    
    # 添加额外的元数据
    metadata = {
        'user': 'demo_user',
        'application': 'screenshot_demo',
        'version': '1.0.0',
        'description': '演示截图带元数据'
    }
    
    print("📋 正在发送带元数据的截图...")
    success = sender.screenshot_and_send(additional_data=metadata)
    
    if success:
        print("✅ 带元数据的截图发送成功！")
    else:
        print("❌ 带元数据的截图发送失败！")

def check_server_connection():
    """检查服务器连接"""
    print("🔍 检查服务器连接...")
    
    import requests
    try:
        response = requests.get("http://localhost:8080/api/status", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ 服务器连接正常")
            print(f"   - 状态: {data.get('status', 'unknown')}")
            print(f"   - 文件数: {data.get('file_count', 0)}")
            print(f"   - 总大小: {data.get('total_size', 0)} 字节")
            return True
        else:
            print(f"❌ 服务器返回错误: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ 无法连接到服务器: {e}")
        print("💡 请确保服务器已启动: python screenshot_server.py")
        return False

def main():
    """主演示函数"""
    print("🎬 屏幕截图工具演示")
    print("=" * 50)
    
    # 检查服务器连接
    if not check_server_connection():
        print("\n⚠️  请先启动服务器，然后重新运行演示")
        print("启动命令: python screenshot_server.py")
        return
    
    print("\n🚀 开始演示...")
    
    try:
        # 演示1: 基本截图
        demo_basic_usage()
        
        # 演示2: 区域截图
        demo_region_screenshot()
        
        # 演示3: 连续截图
        demo_continuous_screenshot()
        
        # 演示4: 带元数据截图
        demo_with_metadata()
        
        print("\n🎉 所有演示完成！")
        print("📁 截图文件保存在: demo_screenshots/")
        print("🌐 访问 http://localhost:8080 查看Web界面")
        
    except KeyboardInterrupt:
        print("\n\n⏹️ 演示被用户中断")
    except Exception as e:
        print(f"\n❌ 演示过程中出错: {e}")

if __name__ == "__main__":
    main()
