"""Central API router combining all feature modules."""
from fastapi import APIRouter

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
def health_check():
    return {"status": "ok", "service": "Swiggy Campus Connect API", "prototype": True}
