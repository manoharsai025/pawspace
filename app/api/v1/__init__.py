"""API v1 routes."""

from fastapi import APIRouter
from app.api.v1 import signup, auth

router = APIRouter(prefix="/v1")
router.include_router(signup.router)
router.include_router(auth.router)

__all__ = ["router"]
