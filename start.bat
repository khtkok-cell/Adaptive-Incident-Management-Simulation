@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv || goto error
)
.venv\Scripts\python.exe -c "import fastapi,uvicorn,simpy,numpy,pandas,scipy,playwright,pytest,httpx" 2>nul
if errorlevel 1 (
    .venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
)
.venv\Scripts\python.exe start.py
if errorlevel 1 goto error
exit /b 0
:error
echo Verifier Python 3.12 et les dependances. Voir README.md.
pause
exit /b 1
