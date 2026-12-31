FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 app
COPY backend/ backend/
COPY migrations/ migrations/
COPY alembic.ini .
COPY tests/ tests/
USER app
CMD ["python","-m","uvicorn","backend.main:app","--host","0.0.0.0","--port","8000","--root-path","/api"]
