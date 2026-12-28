"""mcpcraft.factory — 应用工厂（无模块级副作用）。

``create_app`` 与辅助函数放在这里，``mcpcraft.main`` 只负责持有默认
``app = create_app()`` 实例，这样 ``from mcpcraft import create_app`` 不会
触达 main 模块、不会构建默认 app、也不会重置宿主的 loguru handler。
"""

from __future__ import annotations

import re
from contextlib import asynccontextmanager
from types import ModuleType
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastmcp.utilities.lifespan import combine_lifespans

from mcpcraft.config import settings
from mcpcraft.routers import example
from mcpcraft.utils.log import Loggers, log


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理。

    - 启动时：如需，初始化日志（configure_logging=True 时）
    - 关闭时：清理资源
    """
    if getattr(app.state, "configure_logging", True):
        Loggers.init_config()
    log.info("Application started | env={} | version={}",
             settings.ENVIRONMENT, settings.VERSION)
    try:
        yield
    finally:
        log.info("Application shutting down...")


_MOUNT_NAME_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]*")
# 与内置路由/文档端点重名的 mount 名会被先注册的路由遮蔽
_RESERVED_MOUNT_NAMES = {"healthz", "docs", "redoc", "openapi.json"}


def _module_parts(module: ModuleType) -> tuple[Any, Any]:
    """从业务模块取出 (mcp, router)。模块需暴露 mcp 和 router 两个属性。"""
    mcp = getattr(module, "mcp", None)
    router = getattr(module, "router", None)
    if mcp is None or router is None:
        raise ValueError(
            f"模块 {getattr(module, '__name__', module)!r} 必须同时暴露 mcp (FastMCP) 和 router (APIRouter)"
        )
    return mcp, router


def create_app(
    extra_modules: dict[str, ModuleType] | None = None,
    *,
    with_example: bool = False,
    configure_logging: bool = True,
) -> FastAPI:
    """构建 FastAPI 应用，并把每个模块的 FastMCP 实例挂载为子应用。

    Args:
        extra_modules: ``{路径前缀: 业务模块}``。模块需暴露 ``mcp``（FastMCP
            实例）和 ``router``（APIRouter）。挂载路径为 ``/{前缀}``。
        with_example: 是否注册内置示例模块（默认 False；示例含 /example/system_info 会暴露 hostname/PID）
        configure_logging: 是否在应用启动（lifespan）时调用
            ``Loggers.init_config()``（会清空已有 loguru handler）。
            宿主已有自己的日志配置时传 False。
    """
    modules: dict[str, ModuleType] = {}
    if with_example:
        modules["example"] = example
    if extra_modules:
        modules.update(extra_modules)

    sub_apps: list[tuple[str, Any]] = []
    routers: list[Any] = []
    for name, module in modules.items():
        if not _MOUNT_NAME_RE.fullmatch(name) or name in _RESERVED_MOUNT_NAMES:
            raise ValueError(
                f"模块挂载名非法：{name!r}（仅允许字母/数字/-/_，且不能与内置路由重名）"
            )
        mcp, router = _module_parts(module)
        # fastmcp 3.x: http_app() 返回的 ASGI 子应用自带 lifespan；
        # path="/" 使 MCP 端点落在 mount 根路径（/{name}）。
        sub_apps.append((name, mcp.http_app(path="/", stateless_http=True)))
        routers.append(router)

    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        lifespan=combine_lifespans(lifespan, *(s.lifespan for _, s in sub_apps)),
    )
    app.state.configure_logging = configure_logging

    if settings.all_cors_origins:
        # 通配 "*" 时不能带 credentials：否则 Starlette 会回显任意 Origin + credentials
        allow_credentials = "*" not in settings.all_cors_origins
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.all_cors_origins,
            allow_credentials=allow_credentials,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        """健康检查端点（不依赖 example 模块，Docker HEALTHCHECK 使用）。"""
        return {"status": "ok", "version": settings.VERSION}

    for router in routers:
        app.include_router(router)
    for name, sub_app in sub_apps:
        app.mount(f"/{name}", app=sub_app)

    return app
