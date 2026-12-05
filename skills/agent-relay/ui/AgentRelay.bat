@echo off
setlocal
set "PORT=8765"
set "URL=http://127.0.0.1:%PORT%"
set "SERVER=%~dp0server.py"

powershell -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing -Uri '%URL%/api/projects' -TimeoutSec 1 | Out-Null; exit 0 } catch { exit 1 }"
if %errorlevel% neq 0 (
    start "AgentRelayServer" /min python "%SERVER%" --port %PORT%
    timeout /t 1 /nobreak >nul
)

where msedge >nul 2>&1
if %errorlevel%==0 (
    start "" msedge --app=%URL%
) else (
    start "" "%URL%"
)
endlocal
