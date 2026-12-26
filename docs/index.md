# mcpcraft

## 架构

```
请求 → FastAPI (HTTP) ─┬→ /example → FastMCP → MCP 工具
                       │             （/streamable-http）
                       └→ /api/... → FastAPI 路由
```

**FastAPI** 作为主容器，承载 HTTP 路由和中间件。
**FastMCP** 挂载为子应用，通过 `http_app()` 暴露 MCP 协议端点。

## 添加新模块

模块 = 暴露 `mcp`（FastMCP）和 `router`（APIRouter）的 Python 模块。参考 `mcpcraft/routers/example.py`：

```python
# my_module.py（放你的项目里）
from fastapi import APIRouter
from fastmcp import FastMCP

mcp = FastMCP(name="my_module")
router = APIRouter(prefix="/my_module", tags=["我的模块"])


@mcp.tool()
@router.get("/your_tool")
async def your_tool(param: str) -> str:
    """工具描述（会给 LLM 看）"""
    return f"result: {param}"
```

```python
# 应用入口
from mcpcraft import create_app
import my_module

app = create_app(extra_modules={"my_module": my_module}, with_example=True)
```

`create_app` 自动完成挂载、路由注册、lifespan 合并。

## 模块可同时做两件事

- **MCP 工具** → 被 AI 智能体调用
- **HTTP 端点** → 被普通 web 客户端调用

不需要分开写两个接口，加两个装饰器就行。
