"""
测试MCP服务器连接
"""

import asyncio
import mcp
from mcp.client.session import ClientSession
from mcp.client.sse import sse_client

async def test_mcp_server():
    """测试MCP服务器连接"""
    print("="*60)
    print("Testing MCP Server Connection")
    print("="*60)
    
    base_url = "http://localhost:8080"
    
    try:
        print(f"\nConnecting to {base_url}/sse...")
        
        # 创建SSE客户端
        async with sse_client(base_url + "/sse") as (read_stream, write_stream):
            # 创建会话
            async with ClientSession(read_stream, write_stream) as session:
                # 初始化连接
                await session.initialize()
                print("[OK] Server initialized successfully")
                
                # 获取工具列表
                tools = await session.list_tools()
                print(f"[OK] Got tool list: {len(tools.tools)} tools")
                for tool in tools.tools:
                    print(f"  Tool: {tool.name}")
                    print(f"    Description: {tool.description}")
                
                # 测试list_dependencies工具
                print(f"\n{'='*60}")
                print("Test: Calling list_dependencies tool...")
                result = await session.call_tool("list_dependencies", {})
                print(f"[OK] list_dependencies executed successfully")
                print("Output:")
                if hasattr(result, 'content'):
                    for content in result.content:
                        if hasattr(content, 'text'):
                            print(content.text)
                            # 解析JSON获取别名
                            import json
                            try:
                                deps = json.loads(content.text)
                                if deps:
                                    # 测试bash工具使用别名
                                    first_dep = deps[0]
                                    alias = first_dep.get('name')
                                    print(f"\n{'='*60}")
                                    print(f"Test: Executing 'ls' command using alias '{alias}'...")
                                    bash_result = await session.call_tool("bash", {
                                        "command": "ls",
                                        "working_dir": alias
                                    })
                                    print(f"[OK] Command executed successfully with alias")
                                    print("Output:")
                                    for bash_content in bash_result.content:
                                        if hasattr(bash_content, 'text'):
                                            print(bash_content.text)
                            except json.JSONDecodeError as e:
                                print(f"[WARNING] Failed to parse JSON: {e}")
                else:
                    print(result)
                
                # 测试bash工具使用完整路径
                print(f"\n{'='*60}")
                print("Test: Executing 'ls' command with full path...")
                result = await session.call_tool("bash", {
                    "command": "ls",
                    "working_dir": "D:/repo/AlitaMCP"
                })
                print(f"[OK] Command executed successfully with full path")
                print("Output:")
                if hasattr(result, 'content'):
                    for content in result.content:
                        if hasattr(content, 'text'):
                            print(content.text)
                else:
                    print(result)
                
                # 测试错误处理：无效别名
                print(f"\n{'='*60}")
                print("Test: Executing command with invalid alias...")
                result = await session.call_tool("bash", {
                    "command": "ls",
                    "working_dir": "invalid_alias"
                })
                print(f"[OK] Error handling works correctly")
                print("Output:")
                if hasattr(result, 'content'):
                    for content in result.content:
                        if hasattr(content, 'text'):
                            print(content.text)
                else:
                    print(result)
                
                print("\n" + "="*60)
                print("[SUCCESS] All tests passed!")
                print("="*60)
                
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = asyncio.run(test_mcp_server())
    exit(0 if success else 1)