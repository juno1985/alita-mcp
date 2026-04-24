"""
依赖库工具实现
"""

import json
import logging
from typing import Any

from ..core import DEPENDENCY_PATHS

logger = logging.getLogger(__name__)


async def list_dependencies_tool() -> str:
    """
    返回所有配置的依赖库列表（名称和完整路径的JSON数组）
    
    Returns:
        依赖库列表的JSON字符串，每个元素包含name和path字段
    """
    try:
        # 输入验证
        if not DEPENDENCY_PATHS:
            logger.info("配置的依赖库列表为空")
            return json.dumps([], ensure_ascii=False, indent=2)
            
        # 转换为JSON数组格式
        dependencies_list = [
            {"name": name, "path": path} 
            for name, path in DEPENDENCY_PATHS.items()
        ]
        return json.dumps(dependencies_list, ensure_ascii=False, indent=2)
    except Exception as e:
        error_msg = f"获取依赖库列表失败: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return f"ERROR: {error_msg}"


def register_dependency_tools(mcp: Any) -> None:
    """
    注册依赖库工具到MCP服务器
    
    Args:
        mcp: FastMCP服务器实例
    """
    @mcp.tool()
    async def list_dependencies() -> str:
        """
        Lists all available external dependency libraries that contain supplementary knowledge and reference code.

        CALL THIS FIRST when you need to explore external repositories for implementation patterns,
        reference code, or specific API usage examples. This helps when the current codebase lacks
        relevant examples or when you need to understand how other projects solve similar problems.

        The returned JSON contains library names and their file system paths. Use the 'name' field
        as a working_dir alias with the 'bash' tool to explore code in that library.

        Example workflow:
        1. Call this tool to see available libraries
        2. Use 'bash' tool with the library name as working_dir to explore:
           - `grep` to search for specific patterns
           - `cat` to read specific files
           - `find` to locate relevant code

        Returns:
            JSON array with objects containing 'name' (alias) and 'path' (filesystem path) for each library
        """
        return await list_dependencies_tool()
