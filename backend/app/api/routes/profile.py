"""Student profile, saved restaurants, and preferences routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.models import Event, EventParticipant, Post, Restaurant, SavedPost, SavedRestaurant, StudentProfile, User
from app.schemas.schemas import ProfileUpdateRequest
from app.services.serializers import serialize_event, serialize_post, serialize_private_user, serialize_restaurant

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("")
def read_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user = (
        db.query(User)
        .options(joinedload(User.profile).joinedload(StudentProfile.college), joinedload(User.profile).joinedload(StudentProfile.discovery_location))
        .filter(User.id == current_user.id)
        .first()
    )
    return serialize_private_user(user)


@router.put("")
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")

    update_data = payload.model_dump(exclude_unset=True)
    if "handle" in update_data and update_data["handle"]:
        cleaned = update_data["handle"].strip().lower().replace(" ", "_")
        dup = db.query(StudentProfile).filter(StudentProfile.handle == cleaned, StudentProfile.user_id != current_user.id).first()
        if dup:
            raise HTTPException(status_code=400, detail="That handle is already taken.")
        update_data["handle"] = cleaned

    for field, value in update_data.items():
        setattr(profile, field, value)

    db.commit()
    refreshed = (
        db.query(User)
        .options(joinedload(User.profile).joinedload(StudentProfile.college), joinedload(User.profile).joinedload(StudentProfile.discovery_location))
        .filter(User.id == current_user.id)
        .first()
    )
    return serialize_private_user(refreshed)


@router.get("/saved-restaurants")
def get_saved_restaurants(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(SavedRestaurant)
        .filter(SavedRestaurant.user_id == current_user.id)
        .order_by(SavedRestaurant.created_at.desc())
        .all()
    )
    ids = [row.restaurant_id for row in rows]
    if not ids:
        return []
    restaurants = (
        db.query(Restaurant)
        .options(joinedload(Restaurant.location), joinedload(Restaurant.images), joinedload(Restaurant.deals), joinedload(Restaurant.menus))
        .filter(Restaurant.id.in_(ids))
        .all()
    )
    saved_set = set(ids)
    return [serialize_restaurant(r, saved_ids=saved_set) for r in restaurants]


@router.get("/my-events")
def get_my_events(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    joined_ids = [
        p.event_id
        for p in db.query(EventParticipant).filter(
            EventParticipant.user_id == current_user.id,
            EventParticipant.rsvp_status != "withdrawn",
        ).all()
    ]
    events = (
        db.query(Event)
        .options(joinedload(Event.organiser).joinedload(User.profile), joinedload(Event.participants), joinedload(Event.selected_restaurant), joinedload(Event.city_location), joinedload(Event.college))
        .filter((Event.organiser_id == current_user.id) | (Event.id.in_(joined_ids) if joined_ids else False))
        .order_by(Event.event_date.asc())
        .all()
    )
    return [serialize_event(ev, current_user_id=current_user.id) for ev in events]


@router.get("/saved-posts")
def get_saved_posts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    saved = db.query(SavedPost).filter(SavedPost.user_id == current_user.id).all()
    ids = [s.post_id for s in saved]
    if not ids:
        return []
    posts = (
        db.query(Post)
        .options(joinedload(Post.community), joinedload(Post.author).joinedload(User.profile), joinedload(Post.likes), joinedload(Post.comments), joinedload(Post.restaurant), joinedload(Post.event))
        .filter(Post.id.in_(ids), Post.is_hidden == False)  # noqa: E712
        .order_by(Post.created_at.desc())
        .all()
    )
    return [serialize_post(p, current_user_id=current_user.id, saved_post_ids=set(ids)) for p in posts]
