FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends build-essential libpq-dev curl && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8001
HEALTHCHECK --interval=15s --timeout=5s --retries=5 CMD curl -fsS "http://127.0.0.1:${PORT:-8001}/health" || exit 1
CMD ["sh", "-c", "alembic upgrade head && python -m scripts.seed_brands && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8001}"]