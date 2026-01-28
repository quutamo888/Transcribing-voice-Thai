@echo off
echo ==========================================
echo Building Typhoon ASR EXE
echo ==========================================

if not exist .venv (
    echo Error: .venv not found. Run setup.bat first.
    pause
    exit /b
)

echo Activating environment...
call .venv\Scripts\activate

echo Installing PyInstaller...
pip install pyinstaller

echo Cleaning up previous builds...
rmdir /s /q build dist

echo.
echo Starting Build...
echo This will take a while.
echo.

pyinstaller --noconfirm ^
 --onefile ^
 --windowed ^
 --name "TyphoonASR" ^
 --icon=NONE ^
 --hidden-import="sklearn.utils._cython_blas" ^
 --hidden-import="sklearn.neighbors.typedefs" ^
 --hidden-import="sklearn.neighbors.quad_tree" ^
 --hidden-import="sklearn.tree._utils" ^
 --hidden-import="scipy.special.cython_special" ^
 --collect-all "nemo" ^
 --collect-all "typhoon_asr" ^
 --collect-all "librosa" ^
 --collect-all "lhotse" ^
 main.py

echo.
echo ==========================================
echo Build Complete!
echo You can find the EXE in the 'dist' folder.
echo ==========================================
pause
