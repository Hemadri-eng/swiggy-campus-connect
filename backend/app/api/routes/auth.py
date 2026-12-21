"""Authentication routes: register, login, current user."""
import re
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.database.session import get_db
from app.models.models import College, Community, CommunityMembership, Location, Notification, StudentProfile, User
from app.schemas.schemas import LoginRequest, RegisterRequest
from app.services.serializers import serialize_private_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")

    college = None
    if payload.college_id:
        college = db.query(College).filter(College.id == payload.college_id).first()
    if not college:
        college = db.query(College).filter(College.is_default == True).first()  # noqa: E712

    location = None
    if payload.discovery_location_id:
        location = db.query(Location).filter(Location.id == payload.discovery_location_id).first()
    if not location:
        location = db.query(Location).filter(Location.is_default == True).first()  # noqa: E712

    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        role="student",
        is_active=True,
    )
    db.add(user)
    db.flush()

    base_handle = re.sub(r"[^a-z0-9]+", "_", payload.full_name.lower()).strip("_")[:24] or "student"
    handle = f"{base_handle}_{user.id}"

    profile = StudentProfile(
        user_id=user.id,
        full_name=payload.full_name.strip(),
        handle=handle,
        college_id=college.id if college else None,
        discovery_location_id=location.id if location else None,
        course=payload.course,
        year=payload.year,
        dietary_preference=payload.dietary_preference or "any",
        budget_preference=150,
        food_preferences=[],
        interests=[],
        is_student_verified=False,
    )
    db.add(profile)

    # Auto-join the default campus community
    default_comm = db.query(Community).filter(Community.category == "campus").first()
    if default_comm:
        db.add(CommunityMembership(community_id=default_comm.id, user_id=user.id))

    db.add(Notification(
        user_id=user.id,
        title="Welcome to Swiggy Campus Connect!",
        body=f"Explore affordable eats in {location.city if location else 'Udaipur'} and connect with {college.short_name if college else 'your campus'}.",
        notif_type="system",
        link="/food",
    ))

    db.commit()

    refreshed = (
        db.query(User)
        .options(joinedload(User.profile).joinedload(StudentProfile.college), joinedload(User.profile).joinedload(StudentProfile.discovery_location))
        .filter(User.id == user.id)
        .first()
    )
    token = create_access_token(subject=str(user.id), role=user.role)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": serialize_private_user(refreshed),
    }


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = (
        db.query(User)
        .options(joinedload(User.profile).joinedload(StudentProfile.college), joinedload(User.profile).joinedload(StudentProfile.discovery_location))
        .filter(User.email == email)
        .first()
    )
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="This account has been deactivated.")

    token = create_access_token(subject=str(user.id), role=user.role)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": serialize_private_user(user),
    }


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user = (
        db.query(User)
        .options(joinedload(User.profile).joinedload(StudentProfile.college), joinedload(User.profile).joinedload(StudentProfile.discovery_location))
        .filter(User.id == current_user.id)
        .first()
    )
    return serialize_private_user(user)
