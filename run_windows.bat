@echo off
chcp 65001 >nul
cd /d "%~dp0"
py shina_app.py
if errorlevel 1 (
 echo Python 3 is not installed or the app could not start.
 pause
)
