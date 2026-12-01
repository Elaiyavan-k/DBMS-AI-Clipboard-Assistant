@echo off
REM DBMS AI Clipboard Assistant - Background Mode launcher
REM Runs silently (no console window) as a single continuous process.
cd /d "%~dp0"

if exist "bot.pid" (
    echo Background bot may already be running. Run Stop.bat first if needed.
    pause
    exit /b
)

start "" /B pyw -3 dbms_bot.py background

REM Save the PID of the pyw process just started (most recent by start time)
powershell -NoProfile -Command "(Get-Process pyw | Sort-Object StartTime -Descending | Select-Object -First 1).Id" > bot.pid

echo DBMS Bot started in background. PID saved to bot.pid.
