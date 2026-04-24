"""
Alita MCP 依赖代码扫描服务器 - 基于MCP FastMCP实现
使用SSE传输协议，支持bash命令执行功能
"""

from mcp.server.fastmcp import FastMCP
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ========== MCP 服务器配置 ==========

# 创建FastMCP服务器实例（配置SSE传输）
mcp = FastMCP(
    name="alita-dependency-scanner",
    instructions="MCP服务器用于在依赖库目录中执行安全的bash命令",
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
