@echo off
rem 一键打包: 生成图标 + PyInstaller 单文件 exe
cd /d "%~dp0"

python -m PyInstaller --version >nul 2>nul
if errorlevel 1 (
  echo 未检测到 PyInstaller, 开始安装...
  python -m pip install pyinstaller
)

echo 生成图标...
python make_icon.py

echo 开始打包...
python -m PyInstaller --noconfirm --clean --onefile --windowed --name 马赛克工具 --icon icon.ico --collect-all tkinterdnd2 mosaic_tool.py

echo.
echo 完成! 产物: dist\马赛克工具.exe
pause
