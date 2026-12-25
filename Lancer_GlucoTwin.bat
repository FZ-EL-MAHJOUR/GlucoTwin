@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto launch
py -3.12 -m venv .venv
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
:launch
".venv\Scripts\python.exe" -m streamlit run app.py
if errorlevel 1 goto failed
exit /b 0
:failed
echo Launch failed. Check Python 3.12 and your Internet connection.
pause
exit /b 1
