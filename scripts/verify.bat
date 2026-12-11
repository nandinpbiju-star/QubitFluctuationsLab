@echo off
cd /d "%~dp0.."
python -m pip install -r requirements.txt
set "PYTHONPATH=%CD%\src"
python -m quantum_fluctuation_lab.verifier %*
pause
