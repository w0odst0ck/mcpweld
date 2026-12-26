#!/usr/bin/env bash
# ── 代码格式化 ──
ruff format mcpcraft/ tests/
ruff check --fix mcpcraft/ tests/
