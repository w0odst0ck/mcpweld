# ── 构建阶段 ──
FROM python:3.12-slim AS builder

WORKDIR /app

# 安装 uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 层 1：依赖（仅随 pyproject/uv.lock 变化）
COPY pyproject.toml uv.lock README.md LICENSE .python-version ./
ENV UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=never
RUN uv sync --no-dev --extra db --extra server --locked --no-install-project

# 层 2：项目本体装进 site-packages（--no-editable，运行阶段不依赖 CWD）
COPY mcpcraft/ ./mcpcraft/
RUN uv sync --no-dev --extra db --extra server --no-editable --locked

# ── 运行阶段 ──
FROM python:3.12-slim

WORKDIR /app

# venv（含 mcpcraft 本体，已装进 site-packages）
COPY --from=builder /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1
# 端口单一来源：CMD/HEALTHCHECK 都用 ${PORT}；compose 的 ports 映射须同步
# 注意：HOST 不参与 uvicorn 绑定（CMD 固定 0.0.0.0），仅日志展示
ENV PORT=8000

# 非 root 运行（uvicorn 监听 8000 > 1024，无需特权）
# 只 chown 可写目录：chown -R /app 会把整个 venv 复制一份新层（镜像翻倍）
RUN useradd --uid 10001 --create-home appuser \
    && mkdir -p /app/logs \
    && chown appuser:appuser /app/logs
USER appuser

# 仅复制运行期需要的仓库文件（不复制源码树，避免遮蔽 site-packages 版本）
COPY --chown=appuser:appuser alembic.ini ./
COPY --chown=appuser:appuser migrations/ ./migrations/

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import os,urllib.request; urllib.request.urlopen(f\"http://127.0.0.1:{os.environ.get('PORT','8000')}/healthz\", timeout=4)"

EXPOSE ${PORT}

CMD ["sh", "-c", "exec uvicorn mcpcraft.main:app --host 0.0.0.0 --port ${PORT}"]
