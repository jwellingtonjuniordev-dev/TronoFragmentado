@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0TRONO_WINDOWS.ps1" Iniciar
set "TRONO_EXIT=%ERRORLEVEL%"
pause
exit /b %TRONO_EXIT%
