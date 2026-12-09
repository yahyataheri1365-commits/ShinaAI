@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Building SHINA AI...
py -m pip install --upgrade pip
py -m pip install -r requirements-build.txt
py -m PyInstaller --noconfirm --clean --onefile --windowed --name ShinaAI shina_app.py
if errorlevel 1 (
  echo Build failed. Check Python installation and internet connection.
  pause
  exit /b 1
)
echo.
echo EXE created: %~dp0dist\ShinaAI.exe
pause
