@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
    python publicar.py
) else (
    py publicar.py
)
set "result=%errorlevel%"
pause
exit /b %result%
