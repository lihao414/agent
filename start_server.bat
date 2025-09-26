@echo off
chcp 65001 >nul
echo ========================================
echo 🚀 启动截图服务器
echo ========================================
echo.
echo 正在启动服务器...
echo 访问地址: http://localhost:8080
echo 按 Ctrl+C 停止服务器
echo.
echo ========================================
python screenshot_server.py
pause
