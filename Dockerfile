FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /srv/ledger
COPY pyproject.toml README.md LICENSE requirements-bootstrap.txt ./
COPY app/ ./app/
RUN python -m pip install --no-cache-dir --upgrade -r requirements-bootstrap.txt \
    && python -m pip install --no-cache-dir .
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
