@echo off
setlocal
rem Previa do cenario procedural: mesmo fluxo do ensaio, com TRONO_ARTE=procedural e dados proprios.
set "TRONO_ARTE=procedural"
set "TRONO_DATA_DIR=%LOCALAPPDATA%\TronoFragmentado\ensaio-cenario-procedural"
cd /d "%~dp0"
py -3.12 localizar_conta.py
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" pause
exit /b %RESULT%
