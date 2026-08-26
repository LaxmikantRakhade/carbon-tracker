import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db
from app.routers import auth, carbon, dashboard, orders, routes, traffic, users, vehicles, weather


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables & seed sample accounts/records
    init_db()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.API_VERSION,
    description="Greenline Carbon Analytics & Smart Logistics Platform API.",
    lifespan=lifespan,
)

# Enable CORS for all origins (frontend development & cross-port access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = "/api/v1"

app.include_router(auth.router, prefix=api_prefix)
app.include_router(users.router, prefix=api_prefix)
app.include_router(vehicles.router, prefix=api_prefix)
app.include_router(orders.router, prefix=api_prefix)
app.include_router(routes.router, prefix=api_prefix)
app.include_router(carbon.router, prefix=api_prefix)
app.include_router(traffic.router, prefix=api_prefix)
app.include_router(weather.router, prefix=api_prefix)
app.include_router(dashboard.router, prefix=api_prefix)


@app.get("/health", tags=["Health"])
@app.get("/api/v1/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "Greenline API", "version": settings.API_VERSION}


# Resolve frontend path
# 1. Look for ../greenline-frontend relative to backend root
# 2. Look for ./frontend or ../frontend
BACKEND_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = (BACKEND_DIR.parent / "greenline-frontend").resolve()
if not FRONTEND_DIR.exists():
    FRONTEND_DIR = (BACKEND_DIR / "static").resolve()


@app.get("/", tags=["Frontend"])
async def serve_frontend_root():
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return JSONResponse({
        "message": "Greenline backend is running",
        "docs": "/docs",
        "health": "/health",
        "api": "/api/v1",
    })


if FRONTEND_DIR.exists():
    app.mount("/app", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend_app")
