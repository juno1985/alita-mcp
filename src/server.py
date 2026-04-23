"""
OpenCode MCP 依赖代码扫描服务器 - 基于MCP FastMCP实现
使用SSE传输协议，支持bash命令执行功能
"""

from mcp.server.fastmcp import FastMCP
import asyncio
import subprocess
import json
import logging
import os
from typing import Any

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ========== 配置 ==========

# 获取项目根目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPENDENCIES_FILE = os.path.join(PROJECT_ROOT, "config", "dependencies.json")

def load_dependencies():
    """加载依赖库配置"""
    try:
        if os.path.exists(DEPENDENCIES_FILE):
            with open(DEPENDENCIES_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return {dep['name']: dep['path'] for dep in config.get('dependencies', [])}
    except Exception as e:
        logger.error(f"加载依赖库配置失败: {e}")
    return {}

DEPENDENCY_PATHS = load_dependencies()

# 白名单命令（基本安全控制）
ALLOWED_COMMANDS = {
    'ls', 'grep', 'cat', 'find', 'head', 'tail', 'wc', 'tree'
}

# ========== MCP 服务器配置 ==========

# 创建FastMCP服务器实例（配置SSE传输）
mcp = FastMCP(
    name="opencode-dependency-scanner",
    instructions="MCP服务器用于在依赖库目录中执行安全的bash命令",
    host="localhost",
    port=8080,
)

@mcp.tool()
async def bash(command: str, working_dir: str) -> str:
    """
    在依赖库目录中执行bash命令（仅支持白名单命令：ls, grep, cat, find, head, tail, wc, tree）
    
    Args:
        command: 要执行的bash命令（只允许ls, grep, cat等安全命令）
        working_dir: 工作目录（必须是依赖库配置中的目录）
    
    Returns:
        命令执行的输出结果
    """
    logger.info(f"执行bash工具: command={command}, working_dir={working_dir}")

    # 安全验证1: 检查工作目录是否在配置的依赖库中
    normalized_working_dir = os.path.abspath(working_dir)
    normalized_paths = {os.path.abspath(path) for path in DEPENDENCY_PATHS.values()}
    
    if normalized_working_dir not in normalized_paths:
        error_msg = f"工作目录不在配置的依赖库中: {working_dir}"
        logger.error(error_msg)
        return f"ERROR: {error_msg}"

    # 安全验证2: 检查命令是否在白名单中
    base_command = command.split()[0] if command.split() else ""
    if base_command not in ALLOWED_COMMANDS:
        error_msg = f"命令不在白名单中: {base_command}。只允许: {', '.join(ALLOWED_COMMANDS)}"
        logger.error(error_msg)
        return f"ERROR: {error_msg}"

    # 执行命令
    try:
        logger.info(f"执行命令: cd {working_dir} && {command}")

        # 使用系统shell执行命令
        shell_cmd = f'cd "{working_dir}" && {command}'

        process = await asyncio.create_subprocess_shell(
            shell_cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            shell=True
        )

        # 设置超时（30秒）
        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=30.0
            )
        except asyncio.TimeoutError:
            process.kill()
            logger.error(f"命令执行超时: {command}")
            return "ERROR: 命令执行超时（30秒）"

        output_text = stdout.decode('utf-8', errors='replace')
        error_text = stderr.decode('utf-8', errors='replace')

        logger.info(f"命令执行完成: exit_code={process.returncode}")

        # 返回结果
        result_text = output_text
        if error_text:
            result_text += f"\n[stderr] {error_text}"

        return result_text

    except Exception as e:
        error_msg = f"命令执行失败: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return f"ERROR: {error_msg}"

# ========== 主程序 ==========

def main():
    """启动MCP服务器"""
    
    logger.info("="*60)
    logger.info("OpenCode MCP 依赖代码扫描服务器 - 基于FastMCP实现")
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