"""Restaurant discovery, filtering, search, detail, menus, and save toggle routes."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user, get_optional_user
from app.database.session import get_db
from app.models.models import Event, Location, MenuItem, Restaurant, RestaurantMenu, SavedRestaurant, StudentDeal, User
from app.services.serializers import serialize_deal, serialize_event, serialize_restaurant

router = APIRouter(tags=["Food Discovery"])


FOOD_CATEGORIES = [
    {"slug": "all", "label": "All"},
    {"slug": "affordable", "label": "Affordable Meals"},
    {"slug": "student-specials", "label": "Student Specials"},
    {"slug": "vegetarian", "label": "Vegetarian"},
    {"slug": "north-indian", "label": "North Indian"},
    {"slug": "south-indian", "label": "South Indian"},
    {"slug": "chinese", "label": "Chinese"},
    {"slug": "italian", "label": "Italian"},
    {"slug": "fast-food", "label": "Fast Food"},
    {"slug": "street-food", "label": "Street Food"},
    {"slug": "desserts", "label": "Desserts"},
    {"slug": "cafes", "label": "Cafes"},
    {"slug": "bakeries", "label": "Bakeries"},
    {"slug": "healthy", "label": "Healthy Food"},
    {"slug": "hotel-dining", "label": "Hotel Dining"},
]


@router.get("/categories")
def list_food_categories():
    return FOOD_CATEGORIES


@router.get("/restaurants")
def list_restaurants(
    location: str = Query(default="udaipur"),
    search: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    cuisine: Optional[str] = Query(default=None),
    max_price: Optional[float] = Query(default=None, ge=0),
    veg_only: Optional[bool] = Query(default=None),
    delivery_only: Optional[bool] = Query(default=None),
    featured_only: Optional[bool] = Query(default=None),
    min_rating: Optional[float] = Query(default=None, ge=0, le=5),
    sort: str = Query(default="featured"),  # featured | price_asc | price_desc | name
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=30, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    loc = db.query(Location).filter(Location.slug == location).first()
    query = (
        db.query(Restaurant)
        .options(
            joinedload(Restaurant.location),
            joinedload(Restaurant.images),
            joinedload(Restaurant.deals),
            joinedload(Restaurant.menus).joinedload(RestaurantMenu.items),
        )
        .filter(Restaurant.is_active == True)  # noqa: E712
    )
    if loc:
        query = query.filter(Restaurant.location_id == loc.id)

    items = query.all()

    # In-memory expressive filtering for SQLite JSON arrays (cuisines, tags)
    filtered = []
    search_low = (search or "").strip().lower()
    cat_low = (category or "").strip().lower()
    cui_low = (cuisine or "").strip().lower()

    for r in items:
        cuisines_low = [c.lower() for c in (r.cuisines or [])]
        tags_low = [t.lower() for t in (r.tags or [])]
        all_item_prices = [it.price for m in (r.menus or []) for it in (m.items or []) if it.is_available]
        all_item_names = " ".join(it.name.lower() for m in (r.menus or []) for it in (m.items or []))

        if veg_only and not r.is_veg_only:
            continue
        if delivery_only and not r.delivery_available:
            continue
        if featured_only and not r.is_featured:
            continue
        if min_rating is not None and (not r.rating_verified or r.rating is None or r.rating < min_rating):
            continue
        if max_price is not None:
            # Match either per-item price <= max_price OR estimated price_for_two/2 <= max_price
            has_affordable_item = any(p <= max_price for p in all_item_prices)
            est_pp = (r.price_for_two / 2) if r.price_for_two else None
            if not (has_affordable_item or (est_pp is not None and est_pp <= max_price)):
                continue

        if cat_low and cat_low != "all":
            if cat_low in ("affordable", "affordable meals"):
                if not ((r.price_for_two and r.price_for_two <= 500) or any(p <= 149 for p in all_item_prices)):
                    continue
            elif cat_low in ("student-specials", "student specials"):
                if not any(d.is_active for d in (r.deals or [])):
                    continue
            elif cat_low == "vegetarian":
                if not r.is_veg_only:
                    continue
            elif cat_low in ("cafes", "cafe"):
                if r.category.lower() != "cafe" and "cafe" not in cuisines_low:
                    continue
            elif cat_low in ("bakeries", "bakery"):
                if r.category.lower() != "bakery" and "bakery" not in cuisines_low:
                    continue
            elif cat_low in ("hotel-dining", "hotel dining"):
                if r.category.lower() != "hotel dining":
                    continue
            elif cat_low in ("street-food", "street food"):
                if r.category.lower() != "street food" and "street food" not in cuisines_low:
                    continue
            elif cat_low in ("desserts", "dessert"):
                if r.category.lower() != "dessert outlet" and "desserts" not in cuisines_low:
                    continue
            elif cat_low in ("healthy", "healthy food"):
                if "healthy food" not in cuisines_low and "healthy" not in tags_low:
                    continue
            else:
                norm_cat = cat_low.replace("-", " ")
                if norm_cat not in r.category.lower() and norm_cat not in cuisines_low:
                    continue

        if cui_low and cui_low not in " ".join(cuisines_low):
            continue

        if search_low:
            blob = f"{r.name} {r.area} {r.category} {r.description or ''} {' '.join(cuisines_low)} {' '.join(tags_low)} {all_item_names}".lower()
            if search_low not in blob:
                continue

        filtered.append(r)

    if sort == "price_asc":
        filtered.sort(key=lambda r: (r.price_for_two or 99999, r.name))
    elif sort == "price_desc":
        filtered.sort(key=lambda r: (-(r.price_for_two or 0), r.name))
    elif sort == "name":
        filtered.sort(key=lambda r: r.name.lower())
    else:
        filtered.sort(key=lambda r: (0 if r.is_featured else 1, r.price_for_two or 99999, r.name))

    total = len(filtered)
    start = (page - 1) * limit
    paged = filtered[start:start + limit]

    saved_ids: set[int] = set()
    if current_user:
        saved_ids = {s.restaurant_id for s in db.query(SavedRestaurant).filter(SavedRestaurant.user_id == current_user.id).all()}

    return {
        "location": loc.city if loc else location,
        "location_slug": loc.slug if loc else location,
        "total": total,
        "page": page,
        "limit": limit,
        "results": [serialize_restaurant(r, saved_ids=saved_ids, include_menus=False) for r in paged],
    }


@router.get("/search")
def universal_search(
    q: str = Query(..., min_length=1, max_length=120),
    location: str = Query(default="udaipur"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    low = q.strip().lower()
    loc = db.query(Location).filter(Location.slug == location).first()

    rest_q = (
        db.query(Restaurant)
        .options(joinedload(Restaurant.location), joinedload(Restaurant.images), joinedload(Restaurant.deals), joinedload(Restaurant.menus).joinedload(RestaurantMenu.items))
        .filter(Restaurant.is_active == True)  # noqa: E712
    )
    if loc:
        rest_q = rest_q.filter(Restaurant.location_id == loc.id)

    matched_restaurants = []
    matched_dishes = []
    for r in rest_q.all():
        blob = f"{r.name} {r.area} {r.category} {' '.join(r.cuisines or [])} {' '.join(r.tags or [])}".lower()
        if low in blob:
            matched_restaurants.append(serialize_restaurant(r))
        for m in (r.menus or []):
            for it in (m.items or []):
                if low in it.name.lower() or (it.description and low in it.description.lower()):
                    matched_dishes.append({
                        "id": it.id,
                        "name": it.name,
                        "price": it.price,
                        "is_veg": it.is_veg,
                        "restaurant_id": r.id,
                        "restaurant_name": r.name,
                        "area": r.area,
                    })

    deals = (
        db.query(StudentDeal)
        .join(Restaurant, StudentDeal.restaurant_id == Restaurant.id)
        .options(joinedload(StudentDeal.restaurant))
        .filter(
            StudentDeal.is_active == True,  # noqa: E712
            Restaurant.location_id == loc.id if loc else True,
        )
        .all()
    )
    matched_deals = [
        serialize_deal(d, include_restaurant=True)
        for d in deals
        if low in f"{d.title} {d.description or ''} {d.restaurant.name}".lower()
    ]

    events_q = db.query(Event).options(joinedload(Event.organiser).joinedload(User.profile), joinedload(Event.participants))
    if not current_user:
        events_q = events_q.filter(Event.visibility == "public")
    matched_events = [
        serialize_event(ev, current_user_id=current_user.id if current_user else None)
        for ev in events_q.all()
        if low in f"{ev.title} {ev.category} {ev.location_text} {ev.description or ''}".lower()
    ]

    return {
        "query": q,
        "location": loc.city if loc else location,
        "restaurants": matched_restaurants[:10],
        "dishes": matched_dishes[:10],
        "deals": matched_deals[:8],
        "events": matched_events[:6],
    }


@router.get("/restaurants/{restaurant_id}")
def get_restaurant_detail(
    restaurant_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    r = (
        db.query(Restaurant)
        .options(
            joinedload(Restaurant.location),
            joinedload(Restaurant.images),
            joinedload(Restaurant.deals),
            joinedload(Restaurant.menus).joinedload(RestaurantMenu.items),
        )
        .filter(Restaurant.id == restaurant_id, Restaurant.is_active == True)  # noqa: E712
        .first()
    )
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found.")

    saved_ids: set[int] = set()
    if current_user:
        is_saved = db.query(SavedRestaurant).filter(
            SavedRestaurant.user_id == current_user.id,
            SavedRestaurant.restaurant_id == restaurant_id,
        ).first()
        if is_saved:
            saved_ids.add(restaurant_id)

    return serialize_restaurant(r, saved_ids=saved_ids, include_menus=True)


@router.post("/restaurants/{restaurant_id}/save")
def toggle_save_restaurant(
    restaurant_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    r = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found.")

    existing = db.query(SavedRestaurant).filter(
        SavedRestaurant.user_id == current_user.id,
        SavedRestaurant.restaurant_id == restaurant_id,
    ).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"saved": False, "message": "Removed from saved spots."}
    db.add(SavedRestaurant(user_id=current_user.id, restaurant_id=restaurant_id))
    db.commit()
    return {"saved": True, "message": "Saved to your favourite spots!"}
