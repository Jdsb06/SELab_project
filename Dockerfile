FROM node:26-slim AS dashboard
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build && npm run budget

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LEDGER_DATABASE=/var/lib/ledger/ledger.sqlite
WORKDIR /srv/ledger
COPY pyproject.toml README.md LICENSE requirements-bootstrap.txt ./
COPY app/ ./app/
COPY --from=dashboard /frontend/dist/ ./app/static/
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && python -m pip install --no-cache-dir --upgrade -r requirements-bootstrap.txt \
    && python -m pip install --no-cache-dir . \
    && python -m pip uninstall --yes setuptools \
    && install -d -m 0750 -o 10001 -g 10001 /var/lib/ledger
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
