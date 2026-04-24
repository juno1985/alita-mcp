#!/bin/bash
# Linux/Mac启动脚本

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "============================================================"
echo "OpenCode MCP Server - Starting"
echo "============================================================"
echo ""
echo "Configuration:"
echo "  - Host: localhost"
echo "  - Port: 8080"
echo "  - SSE endpoint: http://localhost:8080/sse"
echo "  - POST endpoint: http://localhost:8080/messages/"
echo "  - Project root: $PROJECT_ROOT"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "============================================================"

cd "$PROJECT_ROOT"

# Load configuration from .env file
if [ -f ".env" ]; then
    export $(grep -v '^#' .env | xargs)
fi

${VENV_PYTHON} -m src.server