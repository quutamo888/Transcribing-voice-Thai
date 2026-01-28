@echo off
if not exist .venv (
    echo Virtual environment not found. Please run setup.bat first.
    pause
    exit /b
)

echo Starting Typhoon ASR...
call .venv\Scripts\activate
python main.py
pause
