@echo off
echo.
echo ========================================
echo   Python开发服务器启动器
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 错误: 未检测到Python
    echo.
    echo 请先安装Python:
    echo 1. 访问 https://python.org/
    echo 2. 下载并安装Python 3.7+
    echo 3. 确保勾选"Add Python to PATH"
    echo 4. 重新运行此脚本
    echo.
    pause
    exit /b 1
)

echo ✅ Python 已安装
echo.

REM 检查watchdog是否安装
python -c "import watchdog" >nul 2>&1
if %errorlevel% neq 0 (
    echo 📦 正在安装依赖...
    pip install watchdog
    echo.
)

echo 🚀 启动Python开发服务器...
echo.
echo 💡 提示:
echo    - 服务器将在 http://localhost:3000 启动
echo    - 修改文件后浏览器会自动刷新
echo    - 按 Ctrl+C 停止服务器
echo.

python server.py

pause 