# OpenCode MCP 服务器项目

基于Python MCP SDK实现的OpenCode兼容MCP服务器,提供安全的bash命令执行功能。

## 📁 项目结构

```
alita-mcp/
├── src/                  # 源代码
│   └── server.py        # MCP服务器主程序
├── tests/               # 测试文件
│   └── test_connection.py  # 连接测试脚本
├── scripts/             # 启动脚本
│   └── start_server.bat # Windows启动脚本
├── config/              # 配置文件
│   └── dependencies.json # 依赖库配置
├── docs/                # 文档
├── examples/            # 示例文件
├── requirements.txt     # Python依赖
└── README.md           # 项目说明
```

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置依赖库
编辑 `config/dependencies.json` 文件:
```json
{
    "dependencies": [
        {
            "name": "examples",
            "path": "D:/repo/alita-mcp/examples",
            "type": "python"
        }
    ]
}
```

### 3. 启动服务器
```bash
# Windows
scripts\start_server.bat

# Linux/Mac
python src/server.py
```

服务器将在 `http://localhost:8080` 启动。

### 4. 测试连接
```bash
python tests/test_connection.py
```

## 🔧 配置OpenCode客户端

在你的OpenCode项目中创建 `opencode.json` 文件:
```json
{
    "$schema": "https://opencode.ai/config.json",
    "mcp": {
        "alita-wiki-scanner": {
            "type": "remote",
            "url": "http://localhost:8080/sse",
            "enabled": true
        }
    }
}
```

## 📋 功能特性

### MCP工具
- **bash**: 在配置的依赖库目录中执行安全的bash命令

### 安全特性
- ✅ 命令白名单: `ls, grep, cat, find, head, tail, wc, tree`
- ✅ 目录限制: 仅限`dependencies.json`中配置的路径
- ✅ 超时保护: 30秒执行超时
- ✅ 完整的错误处理和日志记录

## 🛠️ 使用方法

### 通过OpenCode CLI
```bash
# 查看MCP状态
bun mcp list

# 测试MCP连接
bun mcp test alita-wiki-scanner
```

### 通过OpenCode AI助手
在与AI助手对话时,可以直接使用bash工具:
```
用户: 请使用bash工具查看examples目录的内容
AI: 我将调用bash工具执行ls命令...
```

## 🔍 技术栈

- **Python MCP SDK**: v1.27.0
- **FastMCP**: 高级MCP服务器框架
- **传输协议**: SSE (Server-Sent Events)
- **MCP协议版本**: 2024-11-05

## 📝 开发说明

### 添加新工具
在 `src/server.py` 中添加新的装饰器函数:
```python
@mcp.tool()
async def your_tool(param: str) -> str:
    """工具描述"""
    # 实现工具逻辑
    return "结果"
```

### 调试日志
如果需要详细日志,修改 `src/server.py` 中的日志级别:
```python
logging.basicConfig(level=logging.DEBUG)
```

## 🐛 故障排除

### 端口占用
如果8080端口被占用,修改 `src/server.py` 中的端口配置:
```python
mcp = FastMCP(
    ...
    port=8081,  # 修改为其他端口
)
```

### 连接失败
1. 确认服务器正在运行
2. 检查 `http://localhost:8080` 是否可访问
3. 验证OpenCode配置中的URL是否正确

### 权限错误
检查 `config/dependencies.json` 中的目录路径是否存在且有读取权限。

## 📄 许可证
与OpenCode项目保持一致

## 🤝 贡献
欢迎提交Issue和Pull Request

## 📞 联系方式
如有问题,请在项目中提交Issue。
