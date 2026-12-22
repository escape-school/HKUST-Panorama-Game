@echo off
setlocal
powershell.exe -NoLogo -NoProfile -File "%~dp0Setup.ps1" -Play
if errorlevel 1 (
    echo.
    echo See README.md for setup instructions.
    pause
    exit /b 1
)
