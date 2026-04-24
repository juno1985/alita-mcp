"""
核心配置加载和依赖库管理
"""

import json
import logging
import os
from .constants import PROJECT_ROOT, DEPENDENCIES_FILE

logger = logging.getLogger(__name__)


def load_dependencies():
    """加载依赖库配置"""
    try:
        if os.path.exists(DEPENDENCIES_FILE):
            with open(DEPENDENCIES_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                
                # 验证配置文件格式
                if not isinstance(config, dict):
                    logger.error(f"依赖库配置文件格式错误: 根节点必须是字典")
                    return {}
                    
                dependencies = config.get('dependencies', [])
                if not isinstance(dependencies, list):
                    logger.error(f"依赖库配置文件格式错误: dependencies必须是数组")
                    return {}
                    
                # 验证每个依赖库的格式
                result = {}
                for dep in dependencies:
                    if not isinstance(dep, dict):
                        logger.warning(f"跳过格式错误的依赖库条目: {dep}")
                        continue
                        
                    if 'name' not in dep or 'path' not in dep:
                        logger.warning(f"依赖库条目缺少name或path字段: {dep}")
                        continue
                        
                    result[dep['name']] = dep['path']
                    
                return result
                
    except FileNotFoundError:
        logger.error(f"依赖库配置文件不存在: {DEPENDENCIES_FILE}")
    except json.JSONDecodeError as e:
        logger.error(f"依赖库配置文件JSON格式错误: {e}")
    except PermissionError:
        logger.error(f"没有权限读取依赖库配置文件: {DEPENDENCIES_FILE}")
    except Exception as e:
        logger.error(f"加载依赖库配置时发生未知错误: {e}", exc_info=True)
        
    return {}


# 加载依赖库配置
DEPENDENCY_PATHS = load_dependencies()


def get_dependency_path(alias: str) -> str:
    """
    根据别名获取依赖库路径
    
    Args:
        alias: 依赖库别名（name字段）
    
    Returns:
        依赖库的完整路径，如果别名不存在则返回原值
    """
    return DEPENDENCY_PATHS.get(alias, alias)
