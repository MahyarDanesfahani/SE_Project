from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[origin.strip() for origin in settings.allowed_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/", tags=["system"])
def root() -> dict[str, str]:
    return {"service": settings.app_name, "status": "ok", "docs": "/docs", "health": "/api/v1/health"}


@app.get(settings.api_v1_prefix, tags=["system"])
def api_root() -> dict[str, str]:
    return {"service": settings.app_name, "status": "ok", "docs": "/docs", "health": f"{settings.api_v1_prefix}/health"}
