@echo off
setlocal
rem Ensaio do cenario procedural (ja e o padrao do jogo): mesmo fluxo, com dados proprios, sem tocar na sua conta.
set "TRONO_ARTE=procedural"
set "TRONO_DATA_DIR=%LOCALAPPDATA%\TronoFragmentado\ensaio-cenario-procedural"
cd /d "%~dp0"
py -3.12 localizar_conta.py
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" pause
exit /b %RESULT%
