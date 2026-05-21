FROM python:3.12-slim

# 安装 uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# 复制依赖文件
COPY pyproject.toml uv.lock ./

# 安装依赖（多 stage build 不暴露源码）
RUN uv sync --frozen --no-dev

# 复制源码
COPY config/ ./config/
COPY src/ ./src/
COPY assets/ ./assets/
COPY scripts/ ./scripts/

# 暴露端口
EXPOSE 5000

# 环境变量（运行时注入）
ENV COZE_WORKLOAD_IDENTITY_API_KEY=""
ENV COZE_INTEGRATION_MODEL_BASE_URL=""
ENV COZE_WORKSPACE_PATH="/app"

# 启动命令
CMD ["python", "src/main.py", "-m", "http", "-p", "5000"]
