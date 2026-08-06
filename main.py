"""
FastAPI application entrypoint.

Run with:
    python main.py

Why the app object lives here: the project package is also named ``app/``,
so ``uvicorn app:app`` would import the package instead of a root ``app.py``.
"""

from contextlib import asynccontextmanager

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

from app.api.prediction_routes import router as prediction_router
from app.api.health_routes import router as health_router
from app.ml import model_store


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Load cached CatBoost model once at startup if accident_model.cbm exists."""
    model_store.load_model_from_disk()
    yield


app = FastAPI(lifespan=lifespan)

# Why: browser frontend (e.g. http://localhost:5500) calls API on :8000.
# Keep credentials=False so allow_origins=["*"] is valid for local dashboards.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

app.include_router(prediction_router)
app.include_router(health_router)

# Serve the vanilla dashboard from the same origin to avoid CORS in local use.
_frontend_dir = Path(__file__).resolve().parent / "frontend"
if _frontend_dir.is_dir():
    app.mount("/ui", StaticFiles(directory=str(_frontend_dir), html=True), name="frontend")


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
