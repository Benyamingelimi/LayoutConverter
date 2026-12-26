@echo off
setlocal
cd /d "%~dp0"
title Install Layout Converter

set "SOURCE=%~dp0dist\LayoutConverter.exe"
set "DEST=%LOCALAPPDATA%\Programs\LayoutConverter"

if not exist "%SOURCE%" (
    echo LayoutConverter.exe was not found.
    echo First run build.bat and make sure the build succeeds.
    pause
    exit /b 1
)

if not exist "%DEST%" mkdir "%DEST%"

rem Close the old version first so Windows can replace its EXE.
taskkill /IM LayoutConverter.exe /F >nul 2>&1
copy /y "%SOURCE%" "%DEST%\LayoutConverter.exe" >nul
if errorlevel 1 (
    echo Could not copy the application.
    pause
    exit /b 1
)

powershell -NoProfile -Command "$startup=[Environment]::GetFolderPath('Startup'); $target=Join-Path $env:LOCALAPPDATA 'Programs\LayoutConverter\LayoutConverter.exe'; $wsh=New-Object -ComObject WScript.Shell; $shortcut=$wsh.CreateShortcut((Join-Path $startup 'LayoutConverter.lnk')); $shortcut.TargetPath=$target; $shortcut.WorkingDirectory=(Split-Path $target); $shortcut.Description='Persian/English keyboard-layout text converter'; $shortcut.Save()"
if errorlevel 1 (
    echo Could not create the Windows Startup shortcut.
    pause
    exit /b 1
)

start "" "%DEST%\LayoutConverter.exe"
echo.
echo Installation completed.
echo The converter will start automatically when you sign in to Windows.
echo Hotkey: Ctrl + *  (Ctrl + Shift + 8 or Ctrl + Numpad *)
echo Its icon is in the notification area near the clock.
echo.
pause
