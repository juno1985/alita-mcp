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
        返回所有配置的依赖库列表（名称和完整路径的JSON数组）
        
        Returns:
            依赖库列表的JSON字符串
        """
        return await list_dependencies_tool()
