@echo off
setlocal
set PYTHONUTF8=1
if defined TECH_BRIEF_DATA_DIR (
    set "LOG_DIR=%TECH_BRIEF_DATA_DIR%"
) else (
    set "LOG_DIR=%CD%\.workspace\tech_brief"
)
set "LOG_FILE=%LOG_DIR%\tech_brief.log"

if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"

python "%~dp0..\tech_brief.py" open %* 2>>"%LOG_FILE%"
if errorlevel 1 (
    echo [Tech Brief] Loi khi mo ban tin. Xem log tai: "%LOG_FILE%"
    pause
    exit /b 1
)
endlocal
