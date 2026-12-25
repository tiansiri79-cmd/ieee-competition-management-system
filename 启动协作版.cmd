@echo off
setlocal
pushd "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Missing .venv. Install requirements.txt in the project virtual environment.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -B studio.py --open
if errorlevel 1 pause
popd
