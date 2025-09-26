# 屏幕截取工具

一个基于Python和pyautogui的屏幕截取工具，支持将截图自动发送到HTTP服务器。

## 功能特性

- 🖥️ **全屏截图** - 支持完整屏幕截取
- 📐 **区域截图** - 支持指定区域截取
- 🔄 **连续截图** - 支持定时连续截取
- 📤 **自动上传** - 自动发送到HTTP服务器
- 💾 **本地保存** - 可选择是否保存到本地
- 📊 **Web界面** - 提供美观的Web管理界面
- 📝 **详细日志** - 完整的操作日志记录

## 安装依赖

```bash
pip install -r requirements.txt
```

## 快速开始

### 1. 启动服务器

首先启动接收截图的HTTP服务器：

```bash
python screenshot_server.py
```

服务器将在 `http://localhost:8080` 启动，你可以通过浏览器访问Web界面。

### 2. 运行截图工具

在另一个终端中运行截图工具：

```bash
python face.py
```

## 使用方法

### 命令行界面

运行 `face.py` 后，会出现交互式菜单：

```
屏幕截取工具
==================================================
1. 单次全屏截图
2. 单次区域截图
3. 连续截图
4. 退出
==================================================
```

#### 选项说明

1. **单次全屏截图** - 截取整个屏幕并发送到服务器
   - 立即截图：马上执行截图
   - 延迟截图：设置延迟时间后执行截图，支持倒计时显示
2. **单次区域截图** - 截取指定区域，需要输入坐标 (left,top,width,height)
3. **连续截图** - 按指定间隔连续截图
4. **定时截图 (5分钟间隔)** - 专门的5分钟间隔截图模式
5. **退出** - 退出程序

### 编程接口

你也可以在代码中直接使用 `ScreenshotSender` 类：

```python
from face import ScreenshotSender

# 创建截图发送器
sender = ScreenshotSender(
    server_url="http://localhost:8080/upload",
    save_local=True,
    local_dir="screenshots"
)

# 单次截图
success = sender.screenshot_and_send()

# 区域截图 (left, top, width, height)
success = sender.screenshot_and_send(region=(100, 100, 800, 600))

# 延迟截图 (延迟3秒)
success = sender.delayed_screenshot(delay=3)

# 连续截图 (间隔5秒，共10次)
sender.continuous_screenshot(interval=5, count=10)

# 5分钟间隔连续截图
sender.continuous_screenshot(interval=300, count=0)  # 无限次
```

## 配置文件

程序支持通过 `config.json` 文件进行配置：

```json
{
    "server": {
        "url": "http://localhost:8080/upload",
        "timeout": 30
    },
    "screenshot": {
        "save_local": true,
        "local_directory": "screenshots",
        "format": "PNG",
        "default_delay": 5,
        "show_countdown": true
    }
}
```

### 配置项说明

- `server.url` - 服务器上传接口地址
- `server.timeout` - 请求超时时间（秒）
- `screenshot.save_local` - 是否保存到本地
- `screenshot.local_directory` - 本地保存目录
- `screenshot.format` - 图片格式
- `screenshot.default_delay` - 默认延迟时间（秒）
- `screenshot.show_countdown` - 是否显示倒计时

## Web管理界面

访问 `http://localhost:8080` 可以看到：

- 📊 **统计信息** - 文件数量、总大小、服务状态
- 📤 **文件上传** - 手动上传图片文件
- 🖼️ **图片预览** - 网格式图片预览
- 🔄 **自动刷新** - 页面自动刷新显示最新内容

## API接口

### 上传文件
```
POST /upload
Content-Type: multipart/form-data

参数:
- image: 图片文件
- timestamp: 时间戳（可选）
- filename: 原始文件名（可选）
```

### 获取状态
```
GET /api/status

返回:
{
    "status": "running",
    "file_count": 10,
    "total_size": 1024000,
    "upload_folder": "received_screenshots"
}
```

### 获取文件列表
```
GET /api/files

返回:
{
    "files": [
        {
            "name": "screenshot_20231225_143022.png",
            "size": 102400,
            "modified": 1703491822.123,
            "url": "/files/screenshot_20231225_143022.png"
        }
    ]
}
```

## 目录结构

```
├── face.py                 # 主程序 - 截图工具
├── screenshot_server.py    # HTTP服务器
├── config.json            # 配置文件
├── requirements.txt       # 依赖列表
├── screenshot_README.md   # 使用说明
├── screenshots/           # 本地截图保存目录
├── received_screenshots/  # 服务器接收的截图目录
└── screenshot.log         # 日志文件
```

## 常见问题

### Q: 截图失败怎么办？
A: 检查是否安装了所有依赖，特别是 `pyautogui` 和 `pillow`。在某些系统上可能需要额外的图形库支持。

### Q: 无法连接到服务器？
A: 确保服务器已启动，检查防火墙设置，确认端口8080未被占用。

### Q: 截图质量不好？
A: 可以在配置文件中调整 `quality` 参数，或者修改图片格式。

### Q: 如何修改服务器端口？
A: 修改 `screenshot_server.py` 中的端口号，同时更新客户端配置中的服务器地址。

### Q: 支持哪些图片格式？
A: 支持 PNG、JPG、JPEG、GIF、BMP、WEBP 格式。

## 安全注意事项

- 🔒 服务器默认绑定到所有网络接口 (0.0.0.0)，生产环境建议修改为 127.0.0.1
- 📁 上传的文件会保存在服务器本地，注意磁盘空间
- 🚫 没有身份验证机制，请在受信任的网络环境中使用
- 📏 默认最大文件大小为16MB，可根据需要调整

## 许可证

MIT License

## 更新日志

### v1.0.0 (2024-01-01)
- 初始版本发布
- 支持基本的截图和上传功能
- 提供Web管理界面
- 支持连续截图模式

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题请提交Issue或联系开发者。
