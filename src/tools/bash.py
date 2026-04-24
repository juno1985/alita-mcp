"""
Bash工具实现
"""

import asyncio
import logging
import os
import re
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
    - 仅支持白名单命令：ls, grep, cat, find, head, tail, wc, tree, echo
    - 支持管道 (|) 在白名单命令之间使用
    - 支持通配符 (* ? {})、引号 (" ')
    - 支持输出重定向到 /dev/null: 2>/dev/null
    - 支持回退操作符 (||) 用于命令失败后的回退处理
    - 不支持命令连接符: &, ;, &&
    - 不支持文件写入: > file (除了 /dev/null)
    - 不支持命令替换: `command` 或 $(command)
    - 仅允许在配置的依赖库目录执行

    Args:
        command: 要执行的bash命令（支持白名单命令及安全管道、通配符等）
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
    
    # 智能安全验证：允许安全的shell特性，阻止危险的命令注入
    # 允许的操作：
    # - 管道: | (允许在白名单命令之间使用)
    # - 通配符: * ? {} (用于文件匹配)
    # - 引号: " ' (用于参数包含空格)
    # - 输出重定向: 如 2>/dev/null (用于忽略错误输出)
    # - 回退操作符: || 仅在 "command || echo 'msg'" 模式下
    # 禁止的操作：
    # - 命令连接符: & ; && (防止命令序列执行)
    # - 文件写入: > file (除了 /dev/null)
    # - 命令替换: `command` 或 $(command) (防止代码注入)

    # 检查命令替换
    if '`' in command or '$(' in command:
        error_msg = f"命令包含禁止的命令替换语法: ` or $()"
        logger.error(error_msg)
        return f"ERROR: {error_msg}"

    # 检查危险的命令连接符 (& ; &&)
    # 允许 || 仅在特定安全模式下使用（command 2>/dev/null || echo "msg"）
    if '&' in command or ';' in command or '&&' in command:
        error_msg = f"命令包含禁止的命令连接符: &, ;, &&"
        logger.error(error_msg)
        return f"ERROR: {error_msg}"

    # 检查 || 的特殊处理：只允许 "command 2>/dev/null || echo" 模式
    if '||' in command:
        # 验证是否是合法的模式，|| 后面的命令也必须在白名单中
        parts = command.split('||')
        for i, part in enumerate(parts):
            part = part.strip()
            base_cmd = part.split()[0] if part.split() else ""
            if base_cmd:
                # 所有 || 分隔的命令都必须在白名单中
                if base_cmd not in ALLOWED_COMMANDS:
                    error_msg = f"回退命令 '{base_cmd}' 不在白名单中。只允许: {', '.join(ALLOWED_COMMANDS)}"
                    logger.error(error_msg)
                    return f"ERROR: {error_msg}"

    # 检查文件写入重定向（只允许 > /dev/null 或 &> /dev/null 或 2> /dev/null）
    # 匹配 > 后面跟着空格然后不是 /dev/null 的情况
    dangerous_redirect_pattern = r'(>\s+|&>\s+|2>\s+)(?!/?dev/null[\s$])'
    if re.search(dangerous_redirect_pattern, command):
        error_msg = f"命令包含禁止的文件写入重定向（只能使用 /dev/null）"
        logger.error(error_msg)
        return f"ERROR: {error_msg}"

    # 检查管道后的命令是否也在白名单中
    if '|' in command:
        commands = [cmd.strip() for cmd in command.split('|')]
        for cmd_with_args in commands:
            # 处理可能包含重定向的情况，如 "head -n 10 < file"
            # 这里我们只关心基础命令
            base_cmd_part = cmd_with_args.split()[0] if cmd_with_args.split() else ""

            # 移除可能的重定向操作符来获取真正的命令
            if '<' in base_cmd_part:
                # 有输入重定向，获取下一个词作为命令
                parts = cmd_with_args.split()
                for p in parts:
                    if p != '<' and not p.startswith('/'):
                        base_cmd_part = p
                        break

            if base_cmd_part and base_cmd_part not in ALLOWED_COMMANDS:
                error_msg = f"管道中的命令不在白名单中: {base_cmd_part}。只允许: {', '.join(ALLOWED_COMMANDS)}"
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
        if error_text:
            logger.info(f"命令执行错误: {error_text}")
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
        Executes safe bash commands in external dependency library directories to explore and analyze code.

        Use this AFTER calling 'list_dependencies' to explore available libraries. This tool helps you
        discover implementation patterns, reference code, and API examples from external repositories.

        Common exploration patterns:
        - `grep -r "function_name" .` - Search for specific function implementations
        - `find . -name "*.py" | head -20` - List Python files to understand structure
        - `cat src/example.py` - Read specific files to see implementation details
        - `ls -la` - Browse directory structure

        IMPORTANT: The working_dir must be either:
        - A library name alias returned by 'list_dependencies'
        - A full path from the 'path' field in 'list_dependencies'

        Supported commands: ls, grep, cat, find, head, tail, wc, tree, echo

        Args:
            command: Bash command to execute (supports whitelist commands, pipes, wildcards)
            working_dir: Directory name alias from list_dependencies or full filesystem path

        Returns:
            Command output with search results or file contents

        Examples:
            - bash("grep -r 'useState' .", "react-library")
            - bash("cat src/components/Button.tsx", "design-system")
            - bash("find . -name '*.test.ts'", "testing-framework")
        """
        return await bash_tool(command, working_dir)
