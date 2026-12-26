@echo off
setlocal
title Uninstall Layout Converter

taskkill /IM LayoutConverter.exe /F >nul 2>&1
powershell -NoProfile -Command "$startup=[Environment]::GetFolderPath('Startup'); Remove-Item -LiteralPath (Join-Path $startup 'LayoutConverter.lnk') -Force -ErrorAction SilentlyContinue"
if exist "%LOCALAPPDATA%\Programs\LayoutConverter" rmdir /s /q "%LOCALAPPDATA%\Programs\LayoutConverter"

echo Startup entry and installed application have been removed.
echo.
pause
