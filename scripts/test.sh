#!/usr/bin/env bash
# ── 测试 ──
uv run pytest tests/ -v --cov=mcpcraft --cov-report=term-missing
