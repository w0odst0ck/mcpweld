"""应用配置 — 基于 pydantic-settings 的环境变量管理。

用法:
    from mcpcraft.config import settings
    settings.PROJECT_NAME    # => "mcpcraft"
    settings.DATABASE_URL    # => 从 .env 或环境变量读取
"""

import os
from typing import Annotated, Any, Literal

from pydantic import AnyUrl, BeforeValidator, computed_field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _package_version() -> str:
    """包版本单一来源：installed metadata（源码检出回退 0.1.0）。"""
    try:
        from importlib.metadata import PackageNotFoundError
        from importlib.metadata import version as _pkg_version

        return _pkg_version("mcpcraft-kit")
    except PackageNotFoundError:
        return "0.1.0"


def _env_file_path() -> str:
    """解析 .env 路径：MCPCRAFT_ENV_FILE 可覆盖（"" 表示禁用）。

    不依赖包安装位置（库形态下 __file__ 在 site-packages），默认跟 CWD 走；
    需要固定路径时用 MCPCRAFT_ENV_FILE 显式指定。
    """
    env = os.environ.get("MCPCRAFT_ENV_FILE")
    if env is not None:
        return env
    # 库形态默认不读 .env：宿主项目同名键（PROJECT_NAME/PORT/ENVIRONMENT...）会污染配置。
    # 需要 .env 时显式设置 MCPCRAFT_ENV_FILE（如 .env 或绝对路径）。
    return ""


def parse_cors(v: Any) -> list[str] | str:
    """解析 CORS 来源：逗号分隔字符串 或 JSON 数组。"""
    if isinstance(v, str) and not v.startswith("["):
        return [i.strip() for i in v.split(",")]
    elif isinstance(v, list | str):
        return v
    raise ValueError(v)


class Settings(BaseSettings):
    """所有配置集中管理，优先从环境变量和 .env 文件读取。"""

    # .env 位置：默认取进程工作目录（宿主项目根），可用 MCPCRAFT_ENV_FILE 覆盖
    # （设为空字符串可禁用 .env 加载）。环境变量优先于 .env，空值不覆盖默认。
    model_config = SettingsConfigDict(
        env_file=(_env_file_path(),),
        env_ignore_empty=True,
        extra="ignore",
    )

    # ── 项目基础 ──────────────────────────────────────────
    PROJECT_NAME: str = "mcpcraft"
    VERSION: str = _package_version()
    ENVIRONMENT: Literal["dev", "test", "uat", "prod"] = "dev"

    @field_validator("ENVIRONMENT", mode="before")
    @classmethod
    def _normalize_environment(cls, v: Any) -> Any:
        """归一化常见别名（production→prod 等）；未知值显式报错，不静默降级。"""
        aliases = {
            "dev": "dev", "development": "dev", "local": "dev",
            "test": "test", "testing": "test",
            "uat": "uat", "staging": "uat",
            "prod": "prod", "production": "prod", "live": "prod",
        }
        if isinstance(v, str):
            key = aliases.get(v.strip().lower())
            if key is None:
                raise ValueError(f"ENVIRONMENT={v!r} 无法识别（可用 dev/test/uat/prod 或其常见别名）")
            return key
        return v

    # ── 服务器 ─────────────────────────────────────────────
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    RELOAD: bool = True  # 仅 dev 环境有效

    # ── CORS ───────────────────────────────────────────────
    BACKEND_CORS_ORIGINS: Annotated[list[AnyUrl | str] | str, BeforeValidator(parse_cors)] = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]

    @computed_field
    @property
    def all_cors_origins(self) -> list[str]:
        return [str(origin).rstrip("/") for origin in self.BACKEND_CORS_ORIGINS]

    # ── 数据库（可选） ──────────────────────────────────────
    DATABASE_URL: str | None = None

    # ── 日志 ───────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/mcpcraft.log"


settings = Settings()
