@echo off
REM DBMS AI Clipboard Assistant - stops the Background Mode process
cd /d "%~dp0"

if not exist "bot.pid" (
    echo No running background bot found ^(bot.pid missing^).
    pause
    exit /b
)

set /p BOTPID=<bot.pid

taskkill /PID %BOTPID% /F >nul 2>&1
if %errorlevel%==0 (
    echo DBMS Bot ^(PID %BOTPID%^) stopped.
) else (
    echo Could not stop PID %BOTPID%. It may already have exited.
)

del bot.pid
