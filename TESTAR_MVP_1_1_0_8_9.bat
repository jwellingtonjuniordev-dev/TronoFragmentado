@echo off
setlocal
set "TRONO_DATA_DIR=%LOCALAPPDATA%\TronoFragmentado\ensaio-1.1.0.8.9"
set "TRONO_PORT=8000"
echo Dados de ensaio: %TRONO_DATA_DIR%
call "%~dp0INICIAR_JOGO.bat"
exit /b %ERRORLEVEL%
