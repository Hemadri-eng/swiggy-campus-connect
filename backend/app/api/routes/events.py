"""Events module ('Plan With Friends') — wizard, invite links, RSVP, food voting & summary."""
import secrets
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user, get_optional_user
from app.database.session import get_db
from app.models.models import (
    College,
    Event,
    EventCategory,
    EventFoodVote,
    EventParticipant,
    Location,
    MenuItem,
    Restaurant,
    RestaurantMenu,
    User,
)
from app.schemas.schemas import EventCreateRequest, EventFoodVoteRequest, EventRSVPRequest, EventUpdateRequest
from app.services.serializers import serialize_event, serialize_restaurant
from app.services.ws_manager import ws_manager

router = APIRouter(prefix="/events", tags=["Plan With Friends — Events"])


def _load_event(db: Session, event_id: Optional[int] = None, invite_code: Optional[str] = None) -> Optional[Event]:
    q = db.query(Event).options(
        joinedload(Event.organiser).joinedload(User.profile),
        joinedload(Event.selected_restaurant),
        joinedload(Event.city_location),
        joinedload(Event.college),
        joinedload(Event.participants).joinedload(EventParticipant.user).joinedload(User.profile),
        joinedload(Event.food_votes).joinedload(EventFoodVote.user).joinedload(User.profile),
    )
    if event_id is not None:
        return q.filter(Event.id == event_id).first()
    if invite_code is not None:
        return q.filter(Event.invite_code == invite_code).first()
    return None


@router.get("/categories")
def list_event_categories(db: Session = Depends(get_db)):
    cats = db.query(EventCategory).filter(EventCategory.is_active == True).all()  # noqa: E712
    return [{"id": c.id, "slug": c.slug, "name": c.name, "icon": c.icon, "description": c.description} for c in cats]


@router.get("")
def list_events(
    category: Optional[str] = Query(default=None),
    visibility: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    q = db.query(Event).options(
        joinedload(Event.organiser).joinedload(User.profile),
        joinedload(Event.selected_restaurant),
        joinedload(Event.city_location),
        joinedload(Event.college),
        joinedload(Event.participants),
    )
    if not current_user:
        q = q.filter(Event.visibility == "public")
    elif visibility in ("public", "private"):
        q = q.filter(Event.visibility == visibility)

    if category and category != "all":
        q = q.filter(Event.category == category)

    events = q.order_by(Event.event_date.asc(), Event.created_at.desc()).all()
    uid = current_user.id if current_user else None
    result = []
    for ev in events:
        if ev.visibility == "private" and current_user:
            # Show private events only to organiser, participants, or same-college verified users/admins
            is_member = any(p.user_id == current_user.id for p in ev.participants)
            if ev.organiser_id != current_user.id and not is_member and current_user.role != "admin":
                continue
        result.append(serialize_event(ev, current_user_id=uid))
    return result


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_event(
    payload: EventCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    invite_code = f"SCC-{secrets.token_hex(4).upper()}"
    per_person = payload.per_person_budget
    if per_person is None and payload.total_budget and payload.expected_participants > 0:
        per_person = round(payload.total_budget / payload.expected_participants, 2)

    city_loc_id = payload.city_location_id
    if not city_loc_id:
        default_loc = db.query(Location).filter(Location.is_default == True).first()  # noqa: E712
        city_loc_id = default_loc.id if default_loc else None

    college_id = payload.college_id
    if not college_id:
        default_col = db.query(College).filter(College.is_default == True).first()  # noqa: E712
        college_id = default_col.id if default_col else None

    ev = Event(
        invite_code=invite_code,
        title=payload.title.strip(),
        category=payload.category,
        description=payload.description,
        event_date=payload.event_date,
        event_time=payload.event_time,
        location_text=payload.location_text.strip(),
        city_location_id=city_loc_id,
        college_id=college_id,
        organiser_id=current_user.id,
        selected_restaurant_id=payload.selected_restaurant_id,
        expected_participants=payload.expected_participants,
        total_budget=payload.total_budget,
        per_person_budget=per_person,
        veg_requirement=payload.veg_requirement,
        food_preferences=payload.food_preferences,
        restaurant_preference=payload.restaurant_preference,
        visibility=payload.visibility if payload.visibility in ("public", "private") else "public",
    )
    db.add(ev)
    db.flush()

    db.add(EventParticipant(event_id=ev.id, user_id=current_user.id, rsvp_status="going"))
    db.commit()

    loaded = _load_event(db, event_id=ev.id)
    serialized = serialize_event(loaded, current_user_id=current_user.id, include_details=True)
    if ev.visibility == "public":
        await ws_manager.broadcast("event_created", {"id": ev.id, "title": ev.title, "category": ev.category})
    return serialized


@router.get("/invite/{invite_code}")
def get_event_by_invite(
    invite_code: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    ev = _load_event(db, invite_code=invite_code.upper())
    if not ev:
        raise HTTPException(status_code=404, detail="Event invite link not found.")
    if ev.visibility == "private" and not current_user:
        raise HTTPException(status_code=401, detail="Please sign in as a student to view this private campus event.")
    return serialize_event(ev, current_user_id=current_user.id if current_user else None, include_details=True)


@router.get("/{event_id}")
def get_event_detail(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    ev = _load_event(db, event_id=event_id)
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found.")
    if ev.visibility == "private":
        if not current_user:
            raise HTTPException(status_code=401, detail="Sign in required to access this private event.")
        is_member = any(p.user_id == current_user.id for p in ev.participants)
        if ev.organiser_id != current_user.id and not is_member and current_user.role != "admin":
            raise HTTPException(status_code=403, detail="This private event is restricted to invited members.")
    return serialize_event(ev, current_user_id=current_user.id if current_user else None, include_details=True)


@router.put("/{event_id}")
def update_event(
    event_id: int,
    payload: EventUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ev = db.query(Event).filter(Event.id == event_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found.")
    if ev.organiser_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only the organiser can edit this event.")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(ev, field, value)
    if ev.total_budget and ev.expected_participants:
        ev.per_person_budget = round(ev.total_budget / ev.expected_participants, 2)
    db.commit()
    return serialize_event(_load_event(db, event_id=event_id), current_user_id=current_user.id, include_details=True)


@router.post("/{event_id}/rsvp")
async def rsvp_event(
    event_id: int,
    payload: EventRSVPRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ev = db.query(Event).filter(Event.id == event_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found.")
    if payload.rsvp_status not in ("going", "maybe", "withdrawn"):
        raise HTTPException(status_code=400, detail="Invalid RSVP status.")

    existing = db.query(EventParticipant).filter(
        EventParticipant.event_id == event_id,
        EventParticipant.user_id == current_user.id,
    ).first()
    if existing:
        existing.rsvp_status = payload.rsvp_status
        if payload.dietary_note is not None:
            existing.dietary_note = payload.dietary_note
    else:
        db.add(EventParticipant(
            event_id=event_id,
            user_id=current_user.id,
            rsvp_status=payload.rsvp_status,
            dietary_note=payload.dietary_note,
        ))
    db.commit()
    await ws_manager.broadcast("event_rsvp", {"event_id": event_id, "rsvp_status": payload.rsvp_status})
    return serialize_event(_load_event(db, event_id=event_id), current_user_id=current_user.id, include_details=True)


@router.post("/{event_id}/food-votes")
def add_food_vote(
    event_id: int,
    payload: EventFoodVoteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ev = db.query(Event).filter(Event.id == event_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found.")
    price = payload.estimated_price
    if payload.menu_item_id and price is None:
        item = db.query(MenuItem).filter(MenuItem.id == payload.menu_item_id).first()
        if item:
            price = item.price
    db.add(EventFoodVote(
        event_id=event_id,
        user_id=current_user.id,
        menu_item_id=payload.menu_item_id,
        dish_name=payload.dish_name,
        estimated_price=price,
        quantity=payload.quantity,
    ))
    db.commit()
    return serialize_event(_load_event(db, event_id=event_id), current_user_id=current_user.id, include_details=True)


@router.get("/{event_id}/food-plan")
def get_event_food_plan(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    ev = _load_event(db, event_id=event_id)
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found.")

    per_head = ev.per_person_budget or (
        round(ev.total_budget / ev.expected_participants, 2) if (ev.total_budget and ev.expected_participants) else 250.0
    )

    q = (
        db.query(Restaurant)
        .options(joinedload(Restaurant.location), joinedload(Restaurant.deals), joinedload(Restaurant.menus).joinedload(RestaurantMenu.items), joinedload(Restaurant.images))
        .filter(Restaurant.is_active == True)  # noqa: E712
    )
    if ev.city_location_id:
        q = q.filter(Restaurant.location_id == ev.city_location_id)
    if ev.veg_requirement == "veg_only":
        q = q.filter(Restaurant.has_veg_options == True)  # noqa: E712

    candidates = []
    for r in q.all():
        est_pp = (r.price_for_two / 2) if r.price_for_two else 250.0
        fits_budget = est_pp <= per_head * 1.2
        candidates.append((0 if fits_budget else 1, abs(est_pp - per_head), r))
    candidates.sort(key=lambda t: (t[0], t[1]))
    suggested = [serialize_restaurant(r, include_menus=True) for _, _, r in candidates[:5]]

    # Group food summary from votes
    vote_summary: dict[str, dict] = {}
    estimated_group_total = 0.0
    for v in ev.food_votes:
        key = v.dish_name.strip().lower()
        if key not in vote_summary:
            vote_summary[key] = {
                "dish_name": v.dish_name,
                "total_quantity": 0,
                "unit_price": v.estimated_price or 0.0,
                "line_total": 0.0,
            }
        vote_summary[key]["total_quantity"] += v.quantity
        vote_summary[key]["line_total"] = round(vote_summary[key]["total_quantity"] * vote_summary[key]["unit_price"], 2)
    estimated_group_total = round(sum(item["line_total"] for item in vote_summary.values()), 2)

    return {
        "event_id": ev.id,
        "per_person_budget": per_head,
        "total_budget": ev.total_budget,
        "expected_participants": ev.expected_participants,
        "veg_requirement": ev.veg_requirement,
        "suggested_restaurants": suggested,
        "group_food_summary": list(vote_summary.values()),
        "estimated_group_subtotal": estimated_group_total,
        "within_budget": (estimated_group_total <= ev.total_budget) if ev.total_budget else None,
        "note": "Demo menu pricing used until live Swiggy MCP session is active.",
    }
