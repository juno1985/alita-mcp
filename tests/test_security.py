"""
安全检查单元测试
"""

import unittest
import asyncio
from unittest.mock import patch, MagicMock
from src.tools.bash import bash_tool, resolve_working_alias


class TestSecurityChecks(unittest.TestCase):
    """测试安全检查功能"""
    
    def test_command_whitelist_valid(self):
        """测试有效的白名单命令"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        with patch('src.tools.bash.DEPENDENCY_PATHS', {'test': 'D:/test'}):
            with patch('src.tools.bash.ALLOWED_COMMANDS', {'ls'}):
                result = loop.run_until_complete(
                    bash_tool('ls', 'test')
                )
        
        loop.close()
        self.assertIn("ERROR: 工作目录", result)
        
    def test_command_whitelist_invalid(self):
        """测试无效的黑名单命令"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        with patch('src.tools.bash.DEPENDENCY_PATHS', {'test': 'D:/test'}):
            with patch('src.tools.bash.ALLOWED_COMMANDS', {'ls'}):
                result = loop.run_until_complete(
                    bash_tool('rm -rf', 'test')
                )
        
        loop.close()
        self.assertIn("ERROR: 命令不在白名单中", result)
        
    def test_path_injection_prevention(self):
        """测试防止路径注入"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        with patch('src.tools.bash.DEPENDENCY_PATHS', {'test': 'D:/test'}):
            with patch('src.tools.bash.ALLOWED_COMMANDS', {'ls'}):
                # 测试管道符号
                result = loop.run_until_complete(
                    bash_tool('ls | grep foo', 'test')
                )
        
        loop.close()
        self.assertIn("ERROR: 命令包含禁止的字符", result)
        
    def test_alias_resolution(self):
        """测试别名解析功能"""
        with patch('src.tools.bash.get_dependency_path') as mock_get:
            mock_get.return_value = 'D:/resolved/path'
            
            result = resolve_working_alias('test_alias')
            self.assertEqual(result, 'D:/resolved/path')
            
    def test_alias_not_found(self):
        """测试别名不存在的处理"""
        with patch('src.tools.bash.get_dependency_path') as mock_get:
            mock_get.return_value = 'not_alias'
            
            result = resolve_working_alias('not_alias')
            self.assertEqual(result, 'not_alias')


if __name__ == '__main__':
    unittest.main()
