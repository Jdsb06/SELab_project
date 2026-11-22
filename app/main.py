"""Application entry point for the Day 1 HTTP service."""

from fastapi import FastAPI

app = FastAPI(
    title="Financial Ledger and Digital Wallet API",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
