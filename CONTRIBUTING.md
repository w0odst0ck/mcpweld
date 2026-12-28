# 贡献指南

## 开发环境

```bash
git clone git@github.com:w0odst0ck/MCPForge.git
cd MCPForge
uv sync --extra db          # dev 组 + alembic 迁移依赖
```

## 提交前检查

```bash
ruff check .                # lint 必须干净
pytest                      # 全部测试必须通过
uv build                    # 能正常出包
```

## 写自己的 MCP 模块

参考 `src/mcpcraft/routers/example.py`：模块暴露 `mcp`（FastMCP 实例）和
`router`（APIRouter），然后用 `create_app(extra_modules={"name": module})` 注册。

## 发布流程（维护者）

```bash
# 1. 更新 CHANGELOG.md 的 [Unreleased] → 版本号
# 2. 更新 pyproject.toml 的 version
uv lock && uv build
uv publish dist/*            # token 在 ~/.config/pypi/token
```

注意：PyPI 发布名是 `mcpweld`，import 名是 `mcpcraft`。
