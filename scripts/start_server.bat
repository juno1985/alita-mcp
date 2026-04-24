@echo off
cd /d "%~dp0.."
echo ============================================================
echo OpenCode MCP Server - Starting
echo ============================================================
echo.
echo Configuration:
echo   - Host: localhost
echo   - Port: 8080  
echo   - SSE endpoint: http://localhost:8080/sse
echo   - POST endpoint: http://localhost:8080/messages/
echo   - Project root: %cd%
echo.
echo Press Ctrl+C to stop the server
echo.
echo ============================================================
for /f "tokens=1,2 delims==" %%a in (.env.windows) do (
    set %%a=%%b
)

%VENV_PYTHON% -m src.server