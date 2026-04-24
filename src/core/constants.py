"""
核心常量定义
"""

import os

# 获取项目根目录（从 src/core/constants.py 往上走3级到项目根目录）
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 依赖库配置文件路径
DEPENDENCIES_FILE = os.path.join(PROJECT_ROOT, "config", "dependencies.json")

# 白名单命令（基本安全控制）
ALLOWED_COMMANDS = {
    'ls', 'grep', 'cat', 'find', 'head', 'tail', 'wc', 'tree', 'echo'
}

# 命令执行超时时间（秒）
COMMAND_TIMEOUT = 30.0

# 进程终止等待超时时间（秒）
PROCESS_TERMINATION_TIMEOUT = 5.0
