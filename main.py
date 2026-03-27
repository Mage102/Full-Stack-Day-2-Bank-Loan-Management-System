from fastapi import FastAPI
from fastapi.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings
from app.core.database import engine, Base

import app.models  

from app.controllers.user_controller import router as user_router
from app.controllers.product_controller import router as product_router
from app.controllers.application_controller import router as application_router
from app.controllers.repayment_controller import router as repayment_router

from app.middleware.cors import add_cors_middleware
from app.middleware.logging_middleware import logging_middleware
from app.exceptions.exception_handlers import register_exception_handlers


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "Enterprise Banking Loan Management System — "
            "Clean Architecture with FastAPI + SQLAlchemy + SQLite"
        ),
        docs_url="/docs",
        redoc_url="/redoc",
    )

    add_cors_middleware(app)
    app.add_middleware(BaseHTTPMiddleware, dispatch=logging_middleware)

    register_exception_handlers(app)

    app.include_router(user_router)
    app.include_router(product_router)
    app.include_router(application_router)
    app.include_router(repayment_router)

    Base.metadata.create_all(bind=engine)

    @app.get("/", tags=["Health"])
    def health_check():
        return {
            "status": "ok",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
        }

    return app


app = create_app()
