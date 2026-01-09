"""
API Routers
Thin HTTP layer organized by feature modules
"""
from fastapi import APIRouter

from app.routers.auth import auth_router
from app.routers.questions import questions_router
from app.routers.exams import exam_router
from app.routers.taxonomy import taxonomy_router
from app.routers.documents import documents_router
from app.routers.chat import chat_router
from app.routers.admin import admin_router

# Create main API router
api_router = APIRouter(prefix="/api/v1")

# Include all routers
api_router.include_router(auth_router.router)
api_router.include_router(questions_router.router)
api_router.include_router(exam_router.router)
api_router.include_router(taxonomy_router.router)
api_router.include_router(documents_router.router)
api_router.include_router(chat_router.router)
api_router.include_router(admin_router.router)
