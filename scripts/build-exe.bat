@echo off
chcp 65001 >nul
cd /d "%~dp0.."
python -m pip install pyinstaller --disable-pip-version-check -q
pyinstaller --noconfirm --clean --onefile --windowed --name DepthVideoTool src\depth_video_tool.py
echo.
echo 打包完成：dist\DepthVideoTool.exe
echo 如需分发，请把它复制到 release\ 目录。
pause
