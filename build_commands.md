# PyInstaller 打包命令

## 控制台版本（推荐）
```bash
pyinstaller --onefile --console --name screenshot_tool face.py
```

## 或者使用spec文件
```bash
pyinstaller face.spec --clean --noconfirm
```

## 包含配置文件的完整版本
```bash
pyinstaller --onefile --console --add-data "config.json;." --name screenshot_tool face.py
```

## 参数说明
- `--onefile` 或 `-F`: 打包成单个exe文件
- `--console`: 显示控制台窗口（用于交互）
- `--windowed` 或 `-w`: 不显示控制台窗口
- `--add-data`: 添加数据文件
- `--name`: 指定输出文件名
- `--clean`: 清理临时文件
- `--noconfirm`: 不询问确认

## 测试打包结果
```bash
cd dist
screenshot_tool.exe
```
