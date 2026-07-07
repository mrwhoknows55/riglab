"""Aggregates all route modules under a single API router."""

from fastapi import APIRouter

from app.api.routes import generate, health

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(generate.router)
