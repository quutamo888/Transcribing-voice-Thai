@echo off
echo ==========================================
echo Setting up Typhoon ASR Project
echo ==========================================

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH.
    pause
    exit /b
)

if not exist .venv (
    echo Creating virtual environment...
    python -m venv .venv
) else (
    echo Virtual environment already exists.
)

echo Activating environment...
call .venv\Scripts\activate

echo Installing dependencies...
echo This may take a few minutes (downloading Torch/NeMo)...
pip install -r requirements.txt

echo.
echo ==========================================
echo Setup Complete!
echo You can now run the app using 'run.bat'
echo ==========================================
pause
