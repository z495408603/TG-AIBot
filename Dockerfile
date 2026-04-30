FROM python:3.12-slim

# 关闭字节码写入并强制标准输出实时刷新，便于容器日志查看。
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 先复制依赖声明，便于 Docker 利用层缓存加速重建。
COPY pyproject.toml README.md /app/
COPY src /app/src

RUN python -m pip install --upgrade pip \
    && pip install .

# 轮询模式不需要暴露端口，直接启动主程序即可。
CMD ["python", "-m", "tg_bot_ai.main"]
