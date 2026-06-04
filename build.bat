@echo off
chcp 65001 >nul
setlocal

cd /d "%~dp0"

set APP_NAME=ForzaAutomationToolkit
set MAIN_FILE=main.py

echo.
echo ==============================
echo Building %APP_NAME%
echo ==============================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python not found. Please add Python to your PATH.
    pause
    exit /b 1
)

echo [1/3] Cleaning old build files...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist "%APP_NAME%.spec" del /f /q "%APP_NAME%.spec"

echo [2/3] Running PyInstaller...
python -m PyInstaller ^
    -n "%APP_NAME%" ^
    -F ^
    -w ^
    --uac-admin ^
    "%MAIN_FILE%" ^
    --icon=assets/icon.ico ^
    --add-data "images;images" ^
    --add-data "assets;assets"

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed!
    pause
    exit /b 1
)

echo.
echo [3/3] Build complete!
echo Output: dist\%APP_NAME%.exe
echo.
pause