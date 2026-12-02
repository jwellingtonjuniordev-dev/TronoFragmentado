@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\iniciar_servidor.ps1"
if errorlevel 1 (
 echo.
 echo [Trono] Falha ao iniciar. Consulte a mensagem acima.
 pause
 exit /b 1
)
echo.
echo [Trono] Prima uma tecla para fechar esta janela.
pause >nul
