"""create_app 工厂测试 — 公共 API 契约。"""

import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient
from fastmcp import FastMCP

from mcpcraft import create_app


def _make_module(name: str):
    """构造一个符合 mcp/router 契约的模块对象。"""
    import types

    mod = types.ModuleType(name)
    mod.mcp = FastMCP(name=name)
    mod.router = APIRouter(prefix=f"/{name}", tags=[name])

    @mod.mcp.tool()
    @mod.router.get("/ping")
    async def ping() -> str:
        return "pong"

    return mod


def test_create_app_without_example():
    app = create_app(with_example=False)
    with TestClient(app) as c:
        assert c.get("/example/hello").status_code == 404


def test_create_app_with_extra_module():
    mod = _make_module("mymod")
    app = create_app(extra_modules={"mymod": mod}, with_example=False)
    with TestClient(app) as c:
        r = c.get("/mymod/ping")
        assert r.status_code == 200
        assert r.text == '"pong"'


def test_create_app_invalid_module_name():
    mod = _make_module("bad")
    with pytest.raises(ValueError):
        create_app(extra_modules={"bad/name": mod}, with_example=False)


def test_create_app_module_missing_contract():
    import types

    mod = types.ModuleType("broken")
    with pytest.raises(ValueError):
        create_app(extra_modules={"broken": mod}, with_example=False)


def test_create_app_mcp_endpoint_mounted():
    """挂载的 MCP 子应用可响应 initialize（验证 lifespan 合并生效）。"""
    mod = _make_module("mcpmod")
    app = create_app(extra_modules={"mcpmod": mod}, with_example=False)
    with TestClient(app) as c:
        r = c.post(
            "/mcpmod/",
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "test", "version": "1"},
                },
            },
            headers={"Accept": "application/json, text/event-stream"},
        )
        assert r.status_code == 200
        assert "protocolVersion" in r.text


def test_healthz():
    from mcpcraft import create_app

    app = create_app(with_example=False)
    with TestClient(app) as c:
        r = c.get("/healthz")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"


def test_cors_wildcard_no_credentials(monkeypatch):

    monkeypatch.setenv("BACKEND_CORS_ORIGINS", "*")
    import importlib

    import mcpcraft.config as cfg

    importlib.reload(cfg)
    import mcpcraft.factory as fac

    importlib.reload(fac)
    app = fac.create_app(with_example=False, configure_logging=False)
    with TestClient(app) as c:
        r = c.get("/healthz", headers={"Origin": "https://evil.example"})
        assert r.headers.get("access-control-allow-origin") == "*"
        assert r.headers.get("access-control-allow-credentials") is None


def test_cors_explicit_origin_has_credentials(monkeypatch):

    monkeypatch.setenv("BACKEND_CORS_ORIGINS", "https://app.example")
    import importlib

    import mcpcraft.config as cfg

    importlib.reload(cfg)
    import mcpcraft.factory as fac

    importlib.reload(fac)
    app = fac.create_app(with_example=False, configure_logging=False)
    with TestClient(app) as c:
        r = c.get("/healthz", headers={"Origin": "https://app.example"})
        assert r.headers.get("access-control-allow-origin") == "https://app.example"
        assert r.headers.get("access-control-allow-credentials") == "true"
