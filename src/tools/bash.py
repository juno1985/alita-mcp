"""
Bash工具实现
"""

import asyncio
import logging
import os
from typing import Any

from ..core import DEPENDENCY_PATHS, get_dependency_path, ALLOWED_COMMANDS, COMMAND_TIMEOUT, PROCESS_TERMINATION_TIMEOUT

logger = logging.getLogger(__name__)


def resolve_working_alias(working_dir: str) -> str:
    """
    解析工作目录别名
    
    Args:
        working_dir: 工作目录（可能是别名或完整路径）
    
    Returns:
        解析后的完整路径
    """
    """
    解析工作目录别名
    
    Args:
        working_dir: 工作目录（可能是别名或完整路径）
    
    Returns:
        解析后的完整路径
    """
    # 首先尝试作为别名解析
    resolved_path = get_dependency_path(working_dir)
    
    # 如果解析结果与输入不同，说明是有效的别名
    if resolved_path != working_dir:
        logger.debug(f"使用别名解析: {working_dir} -> {resolved_path}")
        return resolved_path
    
    # 否则返回原始输入（假定是完整路径）
    return working_dir


async def bash_tool(command: str, working_dir: str) -> str:
    """
    在依赖库目录中执行bash命令
    
    安全限制：
    - 仅支持白名单命令：ls, grep, cat, find, head, tail, wc, tree
    - 不支持管道、命令连接符、重定向等特殊字符
    - 仅允许在配置的依赖库目录执行
    
    Args:
        command: 要执行的bash命令（只允许ls, grep, cat等安全命令，不支持管道或命令链）
        working_dir: 工作目录（必须是依赖库配置中的目录，可以使用别名）
    
    Returns:
        命令执行的输出结果，或在验证失败时返回错误信息
    """
    # 输入验证
    if not command or not command.strip():
        error_msg = f"命令不能为空"
        logger.error(error_msg)
        return f"ERROR: {error_msg}"
        
    if not working_dir or not working_dir.strip():
        error_msg = f"工作目录不能为空"
        logger.error(error_msg)
        return f"ERROR: {error_msg}"
    
    logger.info(f"执行bash工具: command={command}, working_dir={working_dir}")

    # 解析工作目录别名
    resolved_working_dir = resolve_working_alias(working_dir)
    
    # 规范化路径（解决Windows路径大小写问题）
    normalized_working_dir = os.path.normcase(os.path.abspath(resolved_working_dir))
    normalized_paths = {os.path.normcase(os.path.abspath(path)) for path in DEPENDENCY_PATHS.values()}
    
    if normalized_working_dir not in normalized_paths:
        error_msg = f"工作目录不在配置的依赖库中: {resolved_working_dir}"
        logger.error(error_msg)
        return f"ERROR: {error_msg}"

    # 安全验证2: 检查命令是否在白名单中
    base_command = command.split()[0] if command.split() else ""
    
    # 检查命令是否在白名单中
    if base_command not in ALLOWED_COMMANDS:
        error_msg = f"命令不在白名单中: {base_command}。只允许: {', '.join(ALLOWED_COMMANDS)}"
        logger.error(error_msg)
        return f"ERROR: {error_msg}"
    
    # 检测管道、命令连接符、重定向等特殊字符，防止命令注入
    dangerous_chars = ['|', '&', ';', '>', '<', '`', '$', '(', ')']
    if any(char in command for char in dangerous_chars):
        error_msg = f"命令包含禁止的字符"
        logger.error(error_msg)
        return f"ERROR: {error_msg}"

    # 执行命令
    try:
        logger.info(f"执行命令: cd {resolved_working_dir} && {command}")

        # 使用系统shell执行命令
        shell_cmd = f'cd "{resolved_working_dir}" && {command}'

        process = await asyncio.create_subprocess_shell(
            shell_cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            shell=True
        )

        # 设置超时（使用配置的超时时间）
        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=COMMAND_TIMEOUT
            )
        except asyncio.TimeoutError:
            process.kill()
            try:
                await asyncio.wait_for(process.wait(), timeout=PROCESS_TERMINATION_TIMEOUT)
            except asyncio.TimeoutError:
                logger.warning(f"进程未在超时后正确终止: PID={process.pid}")
            logger.error(f"命令执行超时: {command}")
            return f"ERROR: 命令执行超时（{COMMAND_TIMEOUT}秒）"

        output_text = stdout.decode('utf-8', errors='replace')
        error_text = stderr.decode('utf-8', errors='replace')
        logger.info(f"命令执行结果: {output_text}")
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


def register_bash_tools(mcp: Any) -> None:
    """
    注册bash工具到MCP服务器
    
    Args:
        mcp: FastMCP服务器实例
    """
    @mcp.tool()
    async def bash(command: str, working_dir: str) -> str:
        """
        在依赖库目录中执行bash命令（仅支持白名单命令：ls, grep, cat, find, head, tail, wc, tree）
        
        Args:
            command: 要执行的bash命令（只允许ls, grep, cat等安全命令）
            working_dir: 工作目录（必须是依赖库配置中的目录，可以使用别名）
        
        Returns:
            命令执行的输出结果
        """
        return await bash_tool(command, working_dir)
