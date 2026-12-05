# Gasha: one image that serves the API, the Telegram webhook, the landing site and the Mini App.
# The frontend must share the backend's origin (CSP connect-src 'self', Mini App URL), so it is
# built here and served by FastAPI rather than deployed as a separate static site.

# --- 1. Build the React app (landing site + Mini App) ----------------------------------------
FROM node:22-slim AS web
WORKDIR /src/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
# Build-time only. Render passes service env vars to Docker builds as build args.
ARG VITE_BOT_USERNAME=""
ARG VITE_DONATE_URL=""
ENV VITE_BOT_USERNAME=$VITE_BOT_USERNAME \
    VITE_DONATE_URL=$VITE_DONATE_URL
RUN npm run build

# --- 2. Python runtime ------------------------------------------------------------------------
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    GASHA_DB_PATH=/var/data/gasha.db \
    PORT=8000
WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY schema.sql pyproject.toml ./
COPY app/ app/
COPY scripts/ scripts/
COPY data/ data/
COPY --from=web /src/frontend/dist frontend/dist

RUN useradd --system --uid 10001 --no-create-home gasha \
    && mkdir -p /var/data \
    && chown -R gasha:gasha /var/data /app/data

EXPOSE 8000

# Starts as root only to take ownership of /var/data (a mounted Render disk is root-owned),
# then drops to the unprivileged user. One worker: the bot and the RAM-only queues live
# in this process. Proxy headers give the real client IP to the per-IP rate limits.
CMD ["sh", "-c", "chown -R gasha:gasha /var/data && exec setpriv --reuid=gasha --regid=gasha --init-groups uvicorn app.main:app --host 0.0.0.0 --port \"$PORT\" --workers 1 --proxy-headers --forwarded-allow-ips='*'"]
