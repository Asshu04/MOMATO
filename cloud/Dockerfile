FROM node:22-alpine AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/index.html frontend/vite.config.js ./
COPY frontend/public/ public/
COPY frontend/src/ src/
RUN sed -i '/<div id="root">/i\    <aside style="text-align:center;padding:8px;background:#201d1a;color:white;font:14px sans-serif">Portfolio demo · Use fictional details only. No real payments or deliveries.</aside>' index.html && npm run build

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && test -s /etc/ssl/certs/ca-certificates.crt && useradd --uid 10001 --create-home app
COPY backend/ backend/
COPY migrations/ migrations/
COPY alembic.ini .
COPY cloud/server.py cloud/server.py
COPY --from=web /web/dist/ frontend/dist/
USER app
CMD ["python", "-m", "cloud.server"]
