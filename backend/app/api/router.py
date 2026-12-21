"""Central API router combining all feature modules."""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.routes import (
    admin,
    assistant,
    auth,
    community,
    deals,
    events,
    locations,
    mcp,
    notifications,
    profile,
    recommendations,
    restaurants,
)
from app.core.config import settings
from app.database.session import engine, get_db

api_router = APIRouter(prefix="/api")

api_router.include_router(auth.router)
api_router.include_router(profile.router)
api_router.include_router(locations.router)
api_router.include_router(restaurants.router)
api_router.include_router(deals.router)
api_router.include_router(recommendations.router)
api_router.include_router(events.router)
api_router.include_router(community.router)
api_router.include_router(assistant.router)
api_router.include_router(mcp.router)
api_router.include_router(notifications.router)
api_router.include_router(admin.router)


@api_router.get("/health", tags=["Health"])
def health_check(response: Response, db: Session = Depends(get_db)):
    db_status = "ok"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {
        "status": "ok" if db_status == "ok" else "degraded",
        "service": "Swiggy Campus Connect API",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "database": db_status,
        "database_dialect": engine.dialect.name,
        "prototype": True,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
