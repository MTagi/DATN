"""
FastAPI Application
Main application factory with MVC architecture
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app.utils.middleware.rate_limit import setup_rate_limiting
from app.utils.config.settings import settings
from app.routers import api_router


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application
    Using MVC architecture with clean separation of concerns
    """
    app = FastAPI(
        title="EduAI - AI-Powered Question Bank",
        version="2.0.0",
        description="MVC Architecture with FastAPI",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    # Setup rate limiting (must be before other middleware)
    setup_rate_limiting(app)

    # Session middleware for OAuth flows
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.secret_key
    )

    # CORS configuration
    allowed_origins = ["*"]  # TODO: Use settings.allowed_origins in production
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Static files
    try:
        app.mount("/media", StaticFiles(directory="media"), name="media")
    except:
        pass  # media directory might not exist

    # Include API routers
    app.include_router(api_router)

    # Health check endpoint
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "version": "2.0.0", "architecture": "MVC"}

    return app


# Create app instance
app = create_app()
