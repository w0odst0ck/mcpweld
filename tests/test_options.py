"""create_app 选项测试 — configure_logging / __getattr__ 边界。"""

import pytest


def test_configure_logging_false_keeps_host_handlers():
    from loguru import logger

    before = len(logger._core.handlers)
    from fastapi.testclient import TestClient

    from mcpcraft import create_app

    app = create_app(with_example=True, configure_logging=False)
    with TestClient(app) as c:
        assert c.get("/example/hello").status_code == 200
    assert len(logger._core.handlers) == before


def test_getattr_unknown_attribute():
    import mcpcraft

    with pytest.raises(AttributeError):
        _ = mcpcraft.no_such_attr


def test_dir_includes_public_names():
    import mcpcraft

    d = dir(mcpcraft)
    for n in ("create_app", "settings", "log"):
        assert n in d
