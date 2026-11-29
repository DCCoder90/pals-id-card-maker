@echo off
echo Installing PALS ID Card Generator dependencies...
pip install "Pillow>=10.0.0" "qrcode[pil]>=7.4.0" "pywin32>=306"
if %errorlevel% neq 0 (
    echo.
    echo Installation failed. Make sure Python and pip are installed and on your PATH.
    pause
    exit /b 1
)
echo.
echo Done! Run  python main.py  or double-click run.bat to start.
pause
