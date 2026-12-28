"""mcpcraft: 可复用的 FastAPI + FastMCP 集成层。

用法:
    from mcpcraft import create_app, settings, log

    app = create_app(extra_modules={"my_module": my_module})

注意：``create_app`` 惰性导入——``import mcpcraft`` 不会构建默认 app，
也不会触发 loguru 全局 handler 重置。
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from mcpcraft.config import Settings, settings

if TYPE_CHECKING:  # 静态类型检查用：运行时由 __getattr__ 惰性提供
    from mcpcraft.factory import create_app as create_app
    from mcpcraft.utils.log import Loggers as Loggers
    from mcpcraft.utils.log import log as log

from mcpcraft.config import _package_version as _pkg_version

__version__ = _pkg_version()

__all__ = [
    "create_app",
    "settings",
    "Settings",
    "Loggers",
    "log",
]


def __getattr__(name: str) -> Any:
    """PEP 562 惰性导出：避免 import mcpcraft 就构建默认 app / 重置日志。"""
    if name == "create_app":
        from mcpcraft.factory import create_app

        value = create_app
    elif name in ("log", "Loggers"):
        from mcpcraft.utils import log as _log_mod

        value = getattr(_log_mod, name)
    else:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    globals()[name] = value  # 缓存：后续访问直接命中模块属性
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
