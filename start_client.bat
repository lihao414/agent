@echo off
chcp 65001 >nul
echo ========================================
echo 📸 启动截图客户端
echo ========================================
echo.
echo 请确保服务器已启动 (运行 start_server.bat)
echo 服务器地址: http://localhost:8080
echo.
echo ========================================
python face.py
pause
