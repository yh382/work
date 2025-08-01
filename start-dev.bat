@echo off
echo.
echo ========================================
echo   个人网站开发服务器启动器
echo ========================================
echo.

REM 检查Node.js是否安装
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 错误: 未检测到Node.js
    echo.
    echo 请先安装Node.js:
    echo 1. 访问 https://nodejs.org/
    echo 2. 下载并安装Node.js
    echo 3. 重新运行此脚本
    echo.
    pause
    exit /b 1
)

echo ✅ Node.js 已安装
echo.

REM 检查依赖是否安装
if not exist "node_modules" (
    echo 📦 正在安装依赖...
    npm install
    echo.
)

echo 🚀 启动开发服务器...
echo.
echo 💡 提示:
echo    - 服务器将在 http://localhost:3000 启动
echo    - 修改文件后浏览器会自动刷新
echo    - 按 Ctrl+C 停止服务器
echo.

node live-server.js

pause 