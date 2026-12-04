"""FastAPI application entry point for Scam Studio by EnfoldAI."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import BRAND_NAME, CORS_ORIGINS, STUDIO_NAME, TAGLINE

app = FastAPI(
    title=f"{STUDIO_NAME} by {BRAND_NAME}",
    description=TAGLINE,
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS + ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "name": f"{STUDIO_NAME} by {BRAND_NAME}",
        "tagline": TAGLINE,
        "docs": "/docs",
        "health": "/api/health",
    }
