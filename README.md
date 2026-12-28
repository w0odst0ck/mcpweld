# mcpweld

> PyPI 发布名 `mcpweld`，import 名仍是 `mcpcraft`（`from mcpcraft import create_app`）。

可复用的 Python 库：**FastAPI + FastMCP 集成层**。用「模块」拼装 MCP server——每个模块同时暴露 MCP 工具（给 AI 调用）和 HTTP 端点（给普通客户端调用）。

## 安装

```bash
pip install mcpweld

# 可选：alembic 迁移依赖（仓库内 migrations/ 使用）
pip install "mcpweld[db]"

# 可选：服务器性能增强（uvicorn[standard]：uvloop/httptools）
pip install "mcpweld[server]"
```

要求 Python 3.12+。

## 快速开始

```python
from mcpcraft import create_app

app = create_app()                          # 空应用（/healthz）
app = create_app(with_example=True)          # 加示例模块（/example）
```

```bash
uvicorn mcpcraft.main:app --reload
curl http://127.0.0.1:8000/healthz
```

### 挂载自己的模块

一个「模块」= 一个 Python 模块，暴露 `mcp`（FastMCP 实例）和 `router`（APIRouter）两个属性：

```python
# my_module.py
from fastapi import APIRouter
from fastmcp import FastMCP

mcp = FastMCP(name="my_module")
router = APIRouter(prefix="/my_module", tags=["我的模块"])


@mcp.tool()
@router.get("/search")
async def search(query: str) -> list:
    """搜索知识库（此描述会暴露给 AI）"""
    return [...]
```

```python
from mcpcraft import create_app
from my_module import router

import my_module

app = create_app(extra_modules={"my_module": my_module})
```

`create_app` 会自动：

1. 对每个模块的 `mcp` 调 `http_app()` 生成 ASGI 子应用，挂到 `/{模块名}`（MCP 协议端点）
2. 把每个 `router` 注册到 FastAPI
3. 用 `combine_lifespans` 合并各子应用与主应用的 lifespan

挂载后 MCP 客户端连接 `http://host:port/{模块名}`。

## 核心 API

| 名称 | 说明 |
|---|---|
| `create_app(extra_modules=None, *, with_example=False, configure_logging=True)` | 构建 FastAPI 应用，挂载并注册所有模块（`with_example=True` 才注册示例） |
| `settings` | 配置实例（`mcpcraft.config.Settings`，读环境变量/.env） |
| `Settings` | 配置类（PROJECT_NAME / HOST / PORT / CORS / LOG_* 等） |
| `Loggers` / `log` | loguru 日志配置与实例（`Loggers.init_config()` 在应用启动 lifespan 中调用，可用 `configure_logging=False` 关掉） |
| `mcpcraft.routers.example` | 内置示例模块（三种工具：hello / system_info / echo） |

### 配置

环境变量（或 `.env`，模板见 `.env-sample`）：

| 变量 | 默认 | 说明 |
|---|---|---|
| `PROJECT_NAME` | `mcpcraft` | 项目名 |
| `ENVIRONMENT` | `dev` | dev / test / uat / prod |
| `HOST` / `PORT` | `127.0.0.1` / `8000` | 监听地址 |
| `RELOAD` | `true` | 仅 dev 环境有效 |
| `BACKEND_CORS_ORIGINS` | localhost:3000, 5173 | 逗号分隔或 JSON 数组 |
| `LOG_LEVEL` / `LOG_FILE` | `INFO` / `logs/mcpcraft.log` | 日志 |
| `DATABASE_URL` | 未设置 | 可选，alembic 迁移用（需 `[db]` extra） |

`.env` 默认**不加载**（库形态避免读宿主项目同名键）；需要时用 `MCPCRAFT_ENV_FILE=.env` 或绝对路径显式指定。

## 项目结构

```
src/mcpcraft/            # 源码（src layout）
├── __init__.py          # 公共 API：create_app / settings / log（惰性导出）
├── factory.py           # create_app() 工厂（无模块级副作用）
├── main.py              # 默认 app 实例（uvicorn mcpcraft.main:app）
├── config.py            # pydantic-settings 配置
├── dependencies.py      # 依赖注入占位
├── routers/
│   └── example.py       # 示例模块（复制它写自己的模块）
└── utils/
    └── log.py           # loguru 封装
tests/                   # 单元测试
migrations/              # alembic 迁移（仓库内使用，需 [db] extra）
```

## 开发

```bash
uv sync --extra db     # 仓库内 alembic 迁移需要 db extra
pytest
ruff check .
uv build
```

## License

MIT

## 更新日志

见 [CHANGELOG.md](CHANGELOG.md)。
