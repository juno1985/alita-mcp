#!/bin/bash
# Linux/Mac重启脚本

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "============================================================"
echo "OpenCode MCP Server - Restarting"
echo "============================================================"
echo ""

# Load configuration from .env file
if [ -f "$PROJECT_ROOT/.env" ]; then
    export $(grep -v '^#' "$PROJECT_ROOT/.env" | xargs)
fi

# 查找并结束正在运行的 ${VENV_PYTHON} -m src.server 进程
echo "检查是否有正在运行的 MCP Server 进程..."
PIDS=$(ps aux | grep "$VENV_PYTHON -m src.server" | grep -v grep | awk '{print $2}')

if [ -z "$PIDS" ]; then
    echo "没有发现正在运行的 MCP Server 进程"
else
    echo "发现正在运行的进程 PID: $PIDS"
    echo "正在结束这些进程..."
    kill $PIDS
    sleep 2
    
    # 检查进程是否已结束
    STILL_RUNNING=$(ps aux | grep "$VENV_PYTHON -m src.server" | grep -v grep | awk '{print $2}')
    if [ -n "$STILL_RUNNING" ]; then
        echo "进程未能正常结束，尝试强制结束..."
        kill -9 $STILL_RUNNING
        sleep 1
    fi
    
    echo "进程已结束"
fi

echo ""
echo "正在启动新的 MCP Server..."
echo ""

cd "$PROJECT_ROOT"
${VENV_PYTHON} -m src.server