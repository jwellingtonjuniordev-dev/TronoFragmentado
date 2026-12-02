@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0TRONO_WINDOWS.ps1" Atualizar
set "TRONO_EXIT=%ERRORLEVEL%"
pause
exit /b %TRONO_EXIT%
