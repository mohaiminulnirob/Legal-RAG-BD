@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Missing project environment. See legal_help\README.md.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -B -m legal_help.launch
if errorlevel 1 pause
