#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
屏幕截取并发送到服务器的工具
使用pyautogui进行屏幕截取，通过HTTP请求发送到服务器
"""

import pyautogui
import requests
import os
import time
import json
from datetime import datetime
from typing import Optional, Tuple
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('screenshot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ScreenshotSender:
    """屏幕截取和发送工具类"""
    
    def __init__(self, server_url: str = "http://localhost:8080/upload", 
                 save_local: bool = True, local_dir: str = "screenshots",
                 config_file: str = "config.json"):
        """
        初始化截图发送器
        
        Args:
            server_url: 服务器上传接口URL
            save_local: 是否保存到本地
            local_dir: 本地保存目录
            config_file: 配置文件路径
        """
        self.server_url = server_url
        self.save_local = save_local
        self.local_dir = local_dir
        self.config = self._load_config(config_file)
        
        # 创建本地保存目录
        if self.save_local and not os.path.exists(self.local_dir):
            os.makedirs(self.local_dir)
            logger.info(f"创建本地保存目录: {self.local_dir}")
    
    def _load_config(self, config_file: str) -> dict:
        """加载配置文件"""
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                logger.info(f"已加载配置文件: {config_file}")
                return config
            else:
                logger.warning(f"配置文件不存在: {config_file}，使用默认配置")
                return {}
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}，使用默认配置")
            return {}
    
    def take_screenshot(self, region: Optional[Tuple[int, int, int, int]] = None) -> str:
        """
        截取屏幕并保存
        
        Args:
            region: 截取区域 (left, top, width, height)，None表示全屏
            
        Returns:
            保存的文件路径
        """
        try:
            # 生成文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            
            if self.save_local:
                filepath = os.path.join(self.local_dir, filename)
            else:
                filepath = filename
            
            # 截取屏幕
            if region:
                screenshot = pyautogui.screenshot(region=region)
                logger.info(f"截取屏幕区域: {region}")
            else:
                screenshot = pyautogui.screenshot()
                logger.info("截取全屏")
            
            # 保存图片
            screenshot.save(filepath)
            logger.info(f"截图已保存: {filepath}")
            
            return filepath
            
        except Exception as e:
            logger.error(f"截图失败: {str(e)}")
            raise
    
    def send_to_server(self, filepath: str, additional_data: Optional[dict] = None) -> bool:
        """
        发送图片到服务器
        
        Args:
            filepath: 图片文件路径
            additional_data: 额外的数据
            
        Returns:
            是否发送成功
        """
        try:
            # 准备文件
            with open(filepath, 'rb') as f:
                files = {'image': (os.path.basename(filepath), f, 'image/png')}
                
                # 准备额外数据
                data = {
                    'timestamp': datetime.now().isoformat(),
                    'filename': os.path.basename(filepath)
                }
                
                if additional_data:
                    data.update(additional_data)
                
                # 发送请求
                response = requests.post(
                    self.server_url,
                    files=files,
                    data=data,
                    timeout=30
                )
                
                if response.status_code == 200:
                    logger.info(f"图片发送成功: {filepath}")
                    logger.info(f"服务器响应: {response.text}")
                    return True
                else:
                    logger.error(f"服务器返回错误: {response.status_code} - {response.text}")
                    return False
                    
        except requests.exceptions.RequestException as e:
            logger.error(f"网络请求失败: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"发送图片失败: {str(e)}")
            return False
    
    def screenshot_and_send(self, region: Optional[Tuple[int, int, int, int]] = None,
                           additional_data: Optional[dict] = None) -> bool:
        """
        截图并发送到服务器
        
        Args:
            region: 截取区域
            additional_data: 额外数据
            
        Returns:
            是否成功
        """
        try:
            # 截图
            filepath = self.take_screenshot(region)
            
            # 发送到服务器
            success = self.send_to_server(filepath, additional_data)
            
            # 如果不需要本地保存且发送成功，删除临时文件
            if not self.save_local and success and os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"删除临时文件: {filepath}")
            
            return success
            
        except Exception as e:
            logger.error(f"截图并发送失败: {str(e)}")
            return False
    
    def delayed_screenshot(self, delay: int = None, region: Optional[Tuple[int, int, int, int]] = None,
                          show_countdown: bool = None, additional_data: Optional[dict] = None) -> bool:
        """
        延迟截图并发送
        
        Args:
            delay: 延迟时间（秒），None时从配置文件读取
            region: 截取区域
            show_countdown: 是否显示倒计时，None时从配置文件读取
            additional_data: 额外数据
            
        Returns:
            是否成功
        """
        # 从配置文件获取默认值
        if delay is None:
            delay = self.config.get('screenshot', {}).get('default_delay', 5)
        
        if show_countdown is None:
            show_countdown = self.config.get('screenshot', {}).get('show_countdown', True)
        
        try:
            logger.info(f"将在 {delay} 秒后进行截图")
            
            if show_countdown:
                print(f"将在 {delay} 秒后进行截图...")
                # 倒计时显示
                for i in range(delay, 0, -1):
                    print(f"\r倒计时: {i} 秒", end="", flush=True)
                    time.sleep(1)
                print("\r正在进行截图...    ")
            else:
                time.sleep(delay)
            
            # 执行截图
            return self.screenshot_and_send(region, additional_data)
            
        except KeyboardInterrupt:
            logger.info("延迟截图被用户中断")
            return False
        except Exception as e:
            logger.error(f"延迟截图失败: {str(e)}")
            return False

    def continuous_screenshot(self, interval: int = 5, count: int = 0,
                            region: Optional[Tuple[int, int, int, int]] = None):
        """
        连续截图并发送
        
        Args:
            interval: 截图间隔（秒）
            count: 截图次数，0表示无限次
            region: 截取区域
        """
        logger.info(f"开始连续截图，间隔: {interval}秒，次数: {'无限' if count == 0 else count}")
        
        screenshot_count = 0
        try:
            while True:
                success = self.screenshot_and_send(region)
                screenshot_count += 1
                
                if success:
                    logger.info(f"第 {screenshot_count} 次截图发送成功")
                    print(f"✓ 第 {screenshot_count} 次截图发送成功")
                else:
                    logger.warning(f"第 {screenshot_count} 次截图发送失败")
                    print(f"✗ 第 {screenshot_count} 次截图发送失败")
                
                # 检查是否达到指定次数
                if count > 0 and screenshot_count >= count:
                    break
                
                # 显示下次截图时间
                if count == 0 or screenshot_count < count:
                    from datetime import timedelta
                    next_time = datetime.now() + timedelta(seconds=interval)
                    print(f"下次截图时间: {next_time.strftime('%H:%M:%S')}")
                
                # 等待间隔
                time.sleep(interval)
                
        except KeyboardInterrupt:
            logger.info("用户中断，停止连续截图")
            print(f"\n连续截图已停止，共完成 {screenshot_count} 次截图")
        except Exception as e:
            logger.error(f"连续截图过程中出错: {str(e)}")
            print(f"连续截图出错: {str(e)}")

def main():
    """主函数 - 演示用法"""
    # 配置参数
    SERVER_URL = "http://localhost:8080/upload"  # 服务器地址
    SAVE_LOCAL = True  # 是否保存到本地
    LOCAL_DIR = "screenshots"  # 本地保存目录
    
    # 创建截图发送器
    sender = ScreenshotSender(
        server_url=SERVER_URL,
        save_local=SAVE_LOCAL,
        local_dir=LOCAL_DIR
    )
    
    print("屏幕截取工具")
    print("=" * 50)
    print("1. 单次全屏截图")
    print("2. 单次区域截图")
    print("3. 连续截图")
    print("4. 定时截图 (5分钟间隔)")
    print("5. 退出")
    print("=" * 50)
    
    while True:
        try:
            choice = input("\n请选择操作 (1-5): ").strip()
            
            if choice == '1':
                # 单次全屏截图
                print("\n单次全屏截图选项:")
                print("1. 立即截图")
                print("2. 延迟截图")
                sub_choice = input("请选择 (1-2, 默认1): ").strip() or "1"
                
                if sub_choice == '1':
                    print("正在进行全屏截图...")
                    success = sender.screenshot_and_send()
                    if success:
                        print("✓ 截图并发送成功！")
                    else:
                        print("✗ 截图或发送失败！")
                        
                elif sub_choice == '2':
                    try:
                        delay = int(input("请输入延迟时间（秒，默认5）: ") or "5")
                        success = sender.delayed_screenshot(delay=delay)
                        if success:
                            print("✓ 延迟截图并发送成功！")
                        else:
                            print("✗ 延迟截图或发送失败！")
                            
                    except ValueError:
                        print("✗ 延迟时间格式不正确！")
                    except KeyboardInterrupt:
                        print("\n⏹️ 延迟截图被用户取消")
                        
                else:
                    print("✗ 无效选择")
            
            elif choice == '2':
                # 单次区域截图
                try:
                    print("请输入截取区域 (格式: left,top,width,height)")
                    print("例如: 100,100,800,600")
                    region_input = input("区域坐标: ").strip()
                    
                    if region_input:
                        region = tuple(map(int, region_input.split(',')))
                        if len(region) != 4:
                            raise ValueError("区域参数必须是4个数字")
                        
                        print(f"正在截取区域 {region}...")
                        success = sender.screenshot_and_send(region=region)
                        if success:
                            print("✓ 区域截图并发送成功！")
                        else:
                            print("✗ 区域截图或发送失败！")
                    else:
                        print("未输入区域，执行全屏截图...")
                        success = sender.screenshot_and_send()
                        if success:
                            print("✓ 全屏截图并发送成功！")
                        else:
                            print("✗ 全屏截图或发送失败！")
                            
                except ValueError as e:
                    print(f"✗ 区域参数格式错误: {e}")
            
            elif choice == '3':
                # 连续截图
                try:
                    interval = int(input("请输入截图间隔（秒，默认5）: ") or "5")
                    count = int(input("请输入截图次数（0表示无限，默认0）: ") or "0")
                    
                    print(f"开始连续截图，间隔 {interval} 秒，按 Ctrl+C 停止...")
                    sender.continuous_screenshot(interval=interval, count=count)
                    
                except ValueError:
                    print("✗ 输入的数字格式不正确！")
                except KeyboardInterrupt:
                    print("\n连续截图已停止")
            
            elif choice == '4':
                # 定时截图 (5分钟间隔)
                print("\n🕐 定时截图模式 (5分钟间隔)")
                print("按 Ctrl+C 停止定时截图")
                
                try:
                    count = int(input("请输入截图次数（0表示无限，默认0）: ") or "0")
                    interval = 300  # 5分钟 = 300秒
                    
                    print(f"开始定时截图，间隔 5 分钟，按 Ctrl+C 停止...")
                    sender.continuous_screenshot(interval=interval, count=count)
                    
                except ValueError:
                    print("✗ 输入的数字格式不正确！")
                except KeyboardInterrupt:
                    print("\n定时截图已停止")
                    
            elif choice == '5':
                print("退出程序")
                break
            
            else:
                print("✗ 无效选择，请输入 1-5")
                
        except KeyboardInterrupt:
            print("\n\n程序被用户中断")
            break
        except Exception as e:
            print(f"✗ 发生错误: {e}")

if __name__ == "__main__":
    main()