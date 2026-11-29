@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\parar_servidor.ps1"
if errorlevel 1 (
 echo.
 echo [Trono] Nao foi possivel parar automaticamente.
 pause
 exit /b 1
)
pause
