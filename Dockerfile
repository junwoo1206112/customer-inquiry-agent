FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PIP_NO_CACHE_DIR=1 \
    MODEL_PROVIDER=fixture \
    INQUIRY_DB_PATH=/app/data/customer_inquiry.db \
    SANDBOX_DB_PATH=/app/data/sandbox_tickets.db \
    SANDBOX_URL=http://127.0.0.1:8090 \
    SANDBOX_TOKEN=local-sandbox-token \
    REVIEWER_ID=demo-reviewer \
    REVIEWER_TOKEN=local-reviewer-token \
    LOCAL_CONTAINER_DEMO=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY app ./app
COPY sandbox_app ./sandbox_app
COPY scripts ./scripts
COPY fixtures ./fixtures

RUN pip install --no-cache-dir . \
    && adduser --disabled-password --gecos "" --uid 10001 appuser \
    && mkdir -p /app/data \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"

# Single container, two local processes: sandbox bound to 127.0.0.1:8090 and gateway on 0.0.0.0:8000.
# This keeps the loopback-only sandbox boundary without exposing the ticket service.
CMD ["python", "scripts/run_local.py", "--provider", "fixture", "--host", "0.0.0.0", "--container-local-demo", "--port", "8000", "--sandbox-port", "8090"]
