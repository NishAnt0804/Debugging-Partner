"""
FastAPI application entry point.
AI Debugging Partner - Backend Server
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .database import Database
from .routes import router
from .models import HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown."""
    await Database.connect()
    yield
    await Database.disconnect()


app = FastAPI(
    title="AI Debugging Partner",
    description="AI-powered debugging assistant providing real-time error explanations and automated code fixes.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(router)


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Check API and database health."""
    db_status = "connected"
    try:
        await Database.client.admin.command("ping")
    except Exception:
        db_status = "disconnected"

    return HealthResponse(
        status="healthy",
        database=db_status,
        version="1.0.0",
    )
