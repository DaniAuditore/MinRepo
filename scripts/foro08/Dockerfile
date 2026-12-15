FROM ghcr.io/astral-sh/uv:0.10.9@sha256:10902f58a1606787602f303954cea099626a4adb02acbac4c69920fe9d278f82 AS uv
FROM python:3.12.13-slim-bookworm@sha256:4766d8b510c428e595d74b9cc5bbb2fae8e26316fffb4adc89908d79aacd58a2
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /backend
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-cache --python /usr/local/bin/python
ENV PATH="/backend/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
COPY . .
