@echo off
setlocal
cd /d "%~dp0"
title Build Layout Converter

echo ================================================
echo   Building Layout Converter for Windows
echo ================================================
echo.

python --version
if errorlevel 1 goto :failed

echo.
echo Installing required packages...
python -m pip install --upgrade -r requirements.txt pyinstaller
if errorlevel 1 goto :failed

echo.
echo Creating the EXE...
python -m PyInstaller --noconfirm --clean --onefile --windowed --name LayoutConverter --collect-all pystray --collect-all PIL LayoutConverter.py
if errorlevel 1 goto :failed

echo.
echo Build completed successfully.
echo EXE: %~dp0dist\LayoutConverter.exe
echo.
pause
exit /b 0

:failed
echo.
echo BUILD FAILED. Check the error messages above.
echo.
pause
exit /b 1
