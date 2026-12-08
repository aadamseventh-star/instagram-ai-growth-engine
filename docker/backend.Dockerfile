# API, Celery workers and beat share this image. FFmpeg is included for the video worker (Stage 5).
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Dependencies first for layer caching.
COPY pyproject.toml ./
RUN mkdir -p backend agents integrations research_engine video_engine publishing analytics scheduler database \
    && for d in backend agents integrations research_engine video_engine publishing analytics scheduler database; do touch $d/__init__.py; done \
    && pip install '.[api,db,worker,ai]' \
    && pip uninstall -y instagram-growth-engine

COPY backend ./backend
COPY agents ./agents
COPY integrations ./integrations
COPY research_engine ./research_engine
COPY video_engine ./video_engine
COPY publishing ./publishing
COPY analytics ./analytics
COPY scheduler ./scheduler
COPY database ./database
COPY config ./config
COPY alembic.ini ./

RUN useradd --system --uid 10001 --home /app app && chown -R app /app
USER app

EXPOSE 8000
CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*"]
