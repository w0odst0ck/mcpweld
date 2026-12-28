"""mcpcraft — 默认应用入口（uvicorn mcpcraft.main:app）。

工厂函数在 mcpcraft.factory；本模块只持有默认实例。
需要自定义模块请用 ``from mcpcraft import create_app``。
"""

from __future__ import annotations

from mcpcraft.config import settings
from mcpcraft.factory import create_app, lifespan

__all__ = ["app", "create_app", "lifespan"]

# 默认应用实例（uvicorn mcpcraft.main:app 及 Dockerfile 使用）
app = create_app(with_example=False)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app="mcpcraft.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD and settings.ENVIRONMENT == "dev",
    )
