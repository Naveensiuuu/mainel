"""
AgriConnect — FastAPI Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from app.database import init_db
from app.routers import farms, alerts, advisories

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # agriconnect/

app = FastAPI(
    title="AgriConnect API",
    description="Privacy-first agricultural intelligence platform for smallholder farmers in India.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — allow frontend dev server and same-origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(farms.router)
app.include_router(alerts.router)
app.include_router(advisories.router)

# Serve frontend static files
_frontend = BASE_DIR / "frontend"
if _frontend.exists():
    app.mount("/static", StaticFiles(directory=str(_frontend)), name="static")


@app.get("/", include_in_schema=False)
async def serve_frontend():
    index = BASE_DIR / "frontend" / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"message": "AgriConnect API is running. Visit /docs for API reference."}


@app.on_event("startup")
async def startup():
    await init_db()
    print("🌱 AgriConnect API started on http://localhost:8000")
    print("📖 Swagger UI: http://localhost:8000/docs")
    print("🖥️  Dashboard: http://localhost:8000/")


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "AgriConnect API", "version": "1.0.0"}
