@echo off
cd /d "%~dp0"
start "Routewise Server" powershell -ExecutionPolicy Bypass -File "%~dp0routewise-server.ps1"
timeout /t 2 >nul
start "" "http://localhost:3000"
