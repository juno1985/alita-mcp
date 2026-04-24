"""
Alita MCP 依赖代码扫描服务器 - 基于MCP FastMCP实现
使用SSE传输协议，支持bash命令执行功能
"""

from mcp.server.fastmcp import FastMCP
import logging
import os
from datetime import datetime

# 配置日志目录
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# 生成基于时间戳的日志文件名
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
log_file = os.path.join(LOG_DIR, f"alita_mcp_{timestamp}.log")

# 配置日志格式
log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
date_format = "%Y-%m-%d %H:%M:%S"

# 创建日志格式器
formatter = logging.Formatter(log_format, datefmt=date_format)

# 获取根日志记录器
root_logger = logging.getLogger()
root_logger.setLevel(logging.DEBUG)

# 移除可能存在的默认处理器
if root_logger.hasHandlers():
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

# 添加控制台处理器
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)
root_logger.addHandler(console_handler)

# 添加文件处理器
file_handler = logging.FileHandler(log_file, encoding="utf-8")
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)
root_logger.addHandler(file_handler)

logger = logging.getLogger(__name__)

# ========== MCP 服务器配置 ==========

# 创建FastMCP服务器实例（配置SSE传输）
mcp = FastMCP(
    name="alita-dependency-scanner",
    instructions="""IMPORTANT: This server provides access to external dependency libraries that contain supplementary knowledge and reference code.

AVAILABLE LIBRARIES:
Use `list_dependencies` first to discover what dependency libraries are available. These contain external code, documentation, and patterns that can help with coding tasks.

WHEN TO USE:
- When OpenCode cannot find specific implementation details in the current codebase
- When searching for similar code patterns in external repositories
- When exploring how other projects solve similar problems
- When looking for reference implementations for unfamiliar APIs or patterns

WORKFLOW:
1. Call `list_dependencies` to see available libraries
2. Use `bash` with commands like `grep`, `cat`, `find` to explore code in those libraries
3. Use the discovered code patterns to inform your implementation""",
    host="localhost",
    port=8888,
)

# 导入并注册工具
from .tools import register_bash_tools, register_dependency_tools
from .core import DEPENDENCY_PATHS, ALLOWED_COMMANDS

# 注册所有工具
register_bash_tools(mcp)
register_dependency_tools(mcp)

# ========== 主程序 ==========

def main():
    """启动MCP服务器"""
    
    logger.info("="*60)
    logger.info("Alita MCP 依赖代码扫描服务器 - 基于FastMCP实现")
    logger.info("="*60)
    logger.info(f"已配置的依赖库: {list(DEPENDENCY_PATHS.keys())}")
    logger.info(f"支持的命令: {', '.join(ALLOWED_COMMANDS)}")
    logger.info("启动服务器...")
    logger.info("主机: localhost:8080")
    logger.info("SSE端点: http://localhost:8080/sse")
    logger.info("="*60)
    
    # 使用FastMCP的run方法启动SSE服务器
    mcp.run(transport='sse')

if __name__ == "__main__":
    main()
