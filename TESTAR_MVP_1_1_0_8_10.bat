@echo off
setlocal
set "TRONO_DATA_DIR=%LOCALAPPDATA%\TronoFragmentado\ensaio-1.1.0.8.10"
cd /d "%~dp0"
py -3.12 localizar_conta.py
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" pause
exit /b %RESULT%
