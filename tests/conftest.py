"""测试配置 — pytest fixtures 和全局设置。"""
import os
import tempfile

import pytest

# settings 是导入时构建的单例，且会读取 .env（默认 CWD/.env）。
# 必须在 import mcpcraft 之前固定环境变量，否则本机 .env 会改变测试结果。
os.environ["MCPCRAFT_ENV_FILE"] = ""  # 测试不读 .env
os.environ["PROJECT_NAME"] = "mcpcraft"
os.environ["ENVIRONMENT"] = "test"  # 固定环境，避免本机值触发 Literal 校验
for _var in ("VERSION", "LOG_FILE", "LOG_LEVEL", "RELOAD", "BACKEND_CORS_ORIGINS", "DATABASE_URL", "HOST", "PORT"):
    os.environ.pop(_var, None)  # 清 ambient 覆盖，回落到默认
os.environ["LOG_FILE"] = os.path.join(tempfile.gettempdir(), "mcpcraft-test.log")  # 不写仓库内日志


@pytest.fixture
def client():
    """返回进入 lifespan 的 FastAPI TestClient（context manager 形式）。"""
    from fastapi.testclient import TestClient

    from mcpcraft import create_app

    app = create_app(with_example=True)
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def _reset_loggers():
    """每个用例前后重置 Loggers 的进程级初始化标记，避免 lifespan 只在首个用例真正生效。"""
    from mcpcraft.utils.log import Loggers

    Loggers.reset()
    yield
    from loguru import logger

    logger.remove()  # 关闭用例期间安装的 stdout / 文件 sink，恢复基线
    Loggers.reset()
