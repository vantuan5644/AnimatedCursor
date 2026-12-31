@echo off
setlocal
cd /d "%~dp0"
py -3 -m venv .venv
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
.venv\Scripts\python.exe tigertrail.py
if errorlevel 1 goto failed
exit /b 0
:failed
echo TigerTrail did not start. Check Python installation and the error above.
pause
exit /b 1
