FROM node:24-bookworm-slim AS frontend
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim-bookworm AS api
ENV PYTHONPATH=/app/backend PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MPLCONFIGDIR=/tmp/matplotlib PAPERPROOF_PYTHON=python
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.lock /app/backend/
RUN python -m pip install --no-cache-dir -r backend/requirements.lock
COPY backend/ backend/
COPY scripts/ scripts/
COPY docs/ docs/
COPY research/ research/
COPY alembic.ini ./
COPY --from=frontend /app/frontend/dist frontend/dist
CMD ["bash", "-ec", "alembic upgrade head && scripts/bootstrap.sh && exec python -m uvicorn paperproof.main:app --host 0.0.0.0 --port 8017 --no-proxy-headers"]
