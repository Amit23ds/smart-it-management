from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.routers.asset import router as asset_router
from app.routers.dashboard import router as dashboard_router
from app.routers.employee import router as employee_router
from app.routers.subscription import router as subscription_router

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="IT Asset and Subscription Management API",
    debug=settings.DEBUG,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(employee_router)
app.include_router(asset_router)
app.include_router(subscription_router)
app.include_router(dashboard_router)


@app.get("/", tags=["System"])
def root() -> dict[str, str]:
    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@app.get("/health", tags=["System"])
def health_check() -> dict[str, str]:
    return {"status": "healthy"}


@app.get("/health/db", tags=["System"])
def database_health(
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:

    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
        }

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable",
        ) from exc
