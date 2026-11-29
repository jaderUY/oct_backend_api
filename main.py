"""Backward-compatible Uvicorn entry point (uvicorn main:app)."""

import os

import uvicorn

from backend.app import app


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
    )
