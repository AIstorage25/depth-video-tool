@echo off
chcp 65001 >nul
cd /d "%~dp0.."
python -m pip install pyinstaller --disable-pip-version-check -q
python -m pip install imageio-ffmpeg --disable-pip-version-check -q
for /f "delims=" %%i in ('python -c "import imageio_ffmpeg, os; print(os.path.join(os.path.dirname(imageio_ffmpeg.__file__), 'binaries'))"') do set FFMPEG_BIN_DIR=%%i
pyinstaller --noconfirm --clean --onefile --windowed --name DepthVideoTool --add-data "%FFMPEG_BIN_DIR%;imageio_ffmpeg/binaries" src\depth_video_tool.py
echo.
echo Build done: dist\DepthVideoTool.exe
echo Copy it to release\ to distribute.
pause
