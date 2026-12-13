@echo off
setlocal
cd /d "%~dp0"
py -3.12 escolher_godot.py
if errorlevel 1 pause
