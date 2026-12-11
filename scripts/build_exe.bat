@echo off
setlocal
cd /d "%~dp0.."
title Building Quantum Fluctuation Lab

echo [1/4] Creating a clean build environment (avoids DLL/version clashes)...
if not exist .buildenv (
    python -m venv .buildenv
    if errorlevel 1 goto :err
)
call .buildenv\Scripts\activate.bat

echo [2/4] Installing requirements...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
python -m pip install --no-deps -e .
if errorlevel 1 goto :err
python -c "import sys,struct;print('Using Python',sys.version.split()[0],str(struct.calcsize('P')*8)+'-bit')"

echo [3/4] Building a single self-contained exe...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
python -m PyInstaller --noconfirm --clean packaging\QuantumFluctuationLab.spec
if errorlevel 1 goto :err

echo [4/4] Done.
echo.
echo Your app: dist\QuantumFluctuationLab.exe  (single file, safe to copy anywhere)
echo.
pause
exit /b 0

:err
echo.
echo BUILD FAILED. Scroll up to see the first error message.
echo Tip: install Python 3.12 (64-bit) from python.org, tick "Add to PATH" and "tcl/tk", then run this again.
pause
exit /b 1
