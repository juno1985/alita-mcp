@echo off
echo ============================================================
echo OpenCode MCP Server - Restarting
echo ============================================================
echo.

echo Stopping MCP Server processes...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *src.server*" 2>nul
timeout /t 2 /nobreak >nul

echo.
echo Starting new MCP Server...
echo.

cd /d "%~dp0.."

for /f "tokens=1,2 delims==" %%a in (.env.windows) do (
    set %%a=%%b
)

%VENV_PYTHON% -m src.server
