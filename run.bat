@echo off
rem 快速马赛克工具 - 启动脚本
cd /d "%~dp0"

set "PY=python"
where py >nul 2>nul && set "PY=py -3"

rem 自动补齐 Pillow 依赖
%PY% -c "import PIL" >nul 2>nul || %PY% -m pip install -r requirements.txt

rem 优先用 pythonw 启动, 不显示黑色控制台
where pythonw >nul 2>nul && (start "" pythonw mosaic_tool.py) || (%PY% mosaic_tool.py)
