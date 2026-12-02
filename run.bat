@echo off
setlocal
cd /d "%~dp0"
echo.
echo  TERABYTE - Automatic Update and Startup
echo  --------------------------------------
where py >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.11 or newer from https://www.python.org/downloads/
  echo During installation, tick "Add Python to PATH".
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  py -3 -m venv .venv
  if errorlevel 1 goto failed
)
echo Checking for Terabyte updates...
".venv\Scripts\python.exe" updater.py
echo Installing required packages...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo.
  echo Created .env. Add your private Google Gemini key after GEMINI_API_KEY=.
  echo Then run this file again.
  start notepad ".env"
  pause
  exit /b 0
)
echo Starting Terabyte...
".venv\Scripts\python.exe" app.py
if errorlevel 1 goto failed
exit /b 0
:failed
echo.
echo Setup or launch failed. Check the message above.
pause
exit /b 1
