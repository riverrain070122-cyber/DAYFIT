@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Run 01_INSTALL_WINDOWS.bat first.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -c "import pandas,numpy"
if errorlevel 1 (
    echo Run 01_INSTALL_WINDOWS.bat first.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" check_project.py
echo Open http://localhost:8510 in your browser. Keep this window open.
".venv\Scripts\python.exe" website.py
pause
