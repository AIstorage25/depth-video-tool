@echo off
chcp 65001 >nul
cd /d "%~dp0.."
python -m pip install -r requirements.txt --disable-pip-version-check -q
python src\depth_video_tool.py
pause
