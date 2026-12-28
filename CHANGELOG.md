# Changelog

本文件记录 mcpweld（import 名 `mcpcraft`）的所有重要变更。格式遵循
[Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循 [Semantic Versioning](https://semver.org/spec/v2.0.0.html)。

## [Unreleased]

## [0.1.0] - 2026-12-28

首次发布到 PyPI。

### Added
- `create_app()` 工厂：把 FastAPI 路由与 FastMCP 工具挂载成一个 MCP server
- 模块契约：每个业务模块暴露 `mcp`（FastMCP）+ `router`（APIRouter），
  通过 `extra_modules={...}` 注册
- `/healthz` 健康检查端点（不依赖示例模块）
- 惰性公共 API 导出（`create_app` / `settings` / `log`，无 import 副作用）
- `MCPCRAFT_ENV_FILE` 显式指定 `.env`（库形态默认不读 CWD/.env）
- 可选 extras：`db`（alembic 迁移）、`server`（uvicorn[standard]）
- PEP 561 类型标记（`py.typed`）+ `TYPE_CHECKING` 静态导出

### Changed
- 由 MCPForge 应用模板（`app/` 包 + mojin_chat 业务模块）重构为可复用库
- 发布名定为 `mcpweld`（`mcpcraft` 与已有项目 `mcp-craft` 撞名被 PyPI 驳回）
- 采用 src layout（`src/mcpcraft/`）

### Removed
- 业务模块 mojin_chat、knowledge 摄入层及对应测试（只保留通用工具）

[Unreleased]: https://github.com/w0odst0ck/MCPForge/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/w0odst0ck/MCPForge/releases/tag/v0.1.0
