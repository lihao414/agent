@echo off
chcp 65001 >nul
echo ========================================
echo 🔨 打包控制台版本截图工具
echo ========================================
echo.
echo 正在使用 PyInstaller 打包...
echo 目标: 控制台应用程序
echo.

pyinstaller face.spec --clean --noconfirm

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ 打包成功！
    echo 📁 可执行文件位置: dist\face.exe
    echo.
    echo 测试运行:
    echo cd dist
    echo face.exe
) else (
    echo.
    echo ❌ 打包失败！
    echo 请检查错误信息
)

echo.
echo ========================================
pause
