@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    where py >nul 2>nul
    if errorlevel 1 (
        python -m venv .venv
        if errorlevel 1 goto fail
    ) else (
        py -3 -m venv .venv
        if errorlevel 1 goto fail
    )
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" check_project.py
if errorlevel 1 echo [NOTICE] See missing files or dependencies above.
echo [DONE] Installation completed. Run 02_RUN_WINDOWS.bat.
pause
exit /b 0
:fail
echo [ERROR] Installation failed. Check Python and internet connection.
pause
exit /b 1
