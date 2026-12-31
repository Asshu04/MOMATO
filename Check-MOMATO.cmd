@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
  python ci\verify.py
) else (
  py -3 ci\verify.py
)
set "result=%ERRORLEVEL%"
pause
exit /b %result%
