"""Locations & Colleges routes (kept strictly independent!)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_optional_user
from app.database.session import get_db
from app.models.models import College, Location, StudentProfile, User
from app.schemas.schemas import LocationSwitchRequest

router = APIRouter(tags=["Locations & Campuses"])


@router.get("/locations")
def list_locations(db: Session = Depends(get_db)):
    rows = db.query(Location).filter(Location.is_active == True).order_by(Location.is_default.desc(), Location.city.asc()).all()  # noqa: E712
    return [
        {
            "id": l.id,
            "slug": l.slug,
            "city": l.city,
            "state": l.state,
            "country": l.country,
            "default_area": l.default_area,
            "latitude": l.latitude,
            "longitude": l.longitude,
            "is_default": l.is_default,
        }
        for l in rows
    ]


@router.get("/colleges")
def list_colleges(db: Session = Depends(get_db)):
    rows = db.query(College).filter(College.is_active == True).order_by(College.is_default.desc(), College.name.asc()).all()  # noqa: E712
    return [
        {
            "id": c.id,
            "slug": c.slug,
            "name": c.name,
            "short_name": c.short_name,
            "city": c.city,
            "state": c.state,
            "address": c.address,
            "is_default": c.is_default,
        }
        for c in rows
    ]


@router.post("/locations/switch")
def switch_discovery_location(
    payload: LocationSwitchRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    loc = db.query(Location).filter(Location.slug == payload.location_slug, Location.is_active == True).first()  # noqa: E712
    if not loc:
        raise HTTPException(status_code=404, detail="Supported location not found.")

    if current_user:
        profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
        if profile:
            profile.discovery_location_id = loc.id
            db.commit()

    return {
        "message": f"Food discovery location switched to {loc.city}, {loc.state}. Campus community remains unchanged.",
        "location": {
            "id": loc.id,
            "slug": loc.slug,
            "city": loc.city,
            "state": loc.state,
            "default_area": loc.default_area,
        },
    }
