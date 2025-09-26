#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试延迟截图功能
"""

import time
from face import ScreenshotSender

def test_delay_screenshot():
    """测试延迟截图功能"""
    print("🧪 测试延迟截图功能")
    print("=" * 40)
    
    # 创建截图发送器
    sender = ScreenshotSender(
        server_url="http://localhost:8080/upload",
        save_local=True,
        local_dir="test_screenshots"
    )
    
    print("测试1: 3秒延迟截图")
    success = sender.delayed_screenshot(delay=3)
    if success:
        print("✅ 延迟截图测试成功")
    else:
        print("❌ 延迟截图测试失败")
    
    time.sleep(1)
    
    print("\n测试2: 使用配置文件默认延迟")
    success = sender.delayed_screenshot()
    if success:
        print("✅ 默认延迟截图测试成功")
    else:
        print("❌ 默认延迟截图测试失败")
    
    print("\n测试3: 5分钟间隔连续截图 (仅1次)")
    try:
        sender.continuous_screenshot(interval=300, count=1)
        print("✅ 5分钟间隔测试完成")
    except KeyboardInterrupt:
        print("⏹️ 测试被用户中断")

if __name__ == "__main__":
    test_delay_screenshot()
