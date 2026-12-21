"""Protected Administrator Panel API — strictly separated from student experience."""
from datetime import datetime, timezone
from pathlib import Path
import re
import secrets
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session, joinedload

from app.core.config import UPLOADS_DIR
from app.core.deps import require_admin
from app.database.session import get_db
from app.integrations.swiggy_mcp.service import mcp_service
from app.models.models import (
    Comment,
    ContentReport,
    Event,
    EventCategory,
    Location,
    MCPConnectionLog,
    MenuItem,
    Post,
    Restaurant,
    RestaurantImage,
    RestaurantMenu,
    StudentDeal,
    User,
)
from app.schemas.schemas import (
    DealCreateRequest,
    EventCategoryCreateRequest,
    MenuItemCreateRequest,
    MenuItemUpdateRequest,
    ReportResolveRequest,
    RestaurantCreateRequest,
    RestaurantImageCreateRequest,
    RestaurantUpdateRequest,
    UserRoleUpdateRequest,
)
from app.services.serializers import serialize_deal, serialize_menu_item, serialize_private_user, serialize_restaurant

router = APIRouter(prefix="/admin", tags=["Admin Panel"], dependencies=[Depends(require_admin)])

ALLOWED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


@router.get("/overview")
def admin_overview(db: Session = Depends(get_db)):
    return {
        "restaurants_total": db.query(Restaurant).count(),
        "restaurants_verified": db.query(Restaurant).filter(Restaurant.is_verified == True).count(),  # noqa: E712
        "menu_items_total": db.query(MenuItem).count(),
        "deals_active": db.query(StudentDeal).filter(StudentDeal.is_active == True).count(),  # noqa: E712
        "users_total": db.query(User).count(),
        "events_total": db.query(Event).count(),
        "posts_total": db.query(Post).count(),
        "open_reports": db.query(ContentReport).filter(ContentReport.status == "open").count(),
        "mcp_status": mcp_service.get_status(),
    }


@router.get("/restaurants")
def admin_list_restaurants(db: Session = Depends(get_db)):
    rows = (
        db.query(Restaurant)
        .options(joinedload(Restaurant.location), joinedload(Restaurant.images), joinedload(Restaurant.deals), joinedload(Restaurant.menus).joinedload(RestaurantMenu.items))
        .order_by(Restaurant.updated_at.desc())
        .all()
    )
    return [serialize_restaurant(r, include_menus=True) for r in rows]


@router.post("/restaurants", status_code=status.HTTP_201_CREATED)
def admin_create_restaurant(payload: RestaurantCreateRequest, db: Session = Depends(get_db)):
    loc = db.query(Location).filter(Location.id == payload.location_id).first()
    if not loc:
        raise HTTPException(status_code=404, detail="Location not found.")

    base_slug = re.sub(r"[^a-z0-9]+", "-", payload.name.lower()).strip("-") or "restaurant"
    slug = base_slug
    if db.query(Restaurant).filter(Restaurant.slug == slug).first():
        slug = f"{base_slug}-{secrets.token_hex(2)}"

    r = Restaurant(
        slug=slug,
        **payload.model_dump(),
        last_verified_at=datetime.now(timezone.utc) if payload.is_verified else None,
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    loaded = db.query(Restaurant).options(joinedload(Restaurant.location), joinedload(Restaurant.images), joinedload(Restaurant.deals), joinedload(Restaurant.menus)).filter(Restaurant.id == r.id).first()
    return serialize_restaurant(loaded, include_menus=True)


@router.put("/restaurants/{restaurant_id}")
def admin_update_restaurant(restaurant_id: int, payload: RestaurantUpdateRequest, db: Session = Depends(get_db)):
    r = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    updates = payload.model_dump(exclude_unset=True)
    for k, v in updates.items():
        setattr(r, k, v)
    if updates.get("is_verified") is True:
        r.last_verified_at = datetime.now(timezone.utc)
    db.commit()
    loaded = db.query(Restaurant).options(joinedload(Restaurant.location), joinedload(Restaurant.images), joinedload(Restaurant.deals), joinedload(Restaurant.menus).joinedload(RestaurantMenu.items)).filter(Restaurant.id == r.id).first()
    return serialize_restaurant(loaded, include_menus=True)


@router.delete("/restaurants/{restaurant_id}")
def admin_delete_restaurant(restaurant_id: int, db: Session = Depends(get_db)):
    r = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    db.delete(r)
    db.commit()
    return {"message": "Restaurant removed."}


@router.post("/restaurants/{restaurant_id}/images", status_code=status.HTTP_201_CREATED)
def admin_add_restaurant_image(restaurant_id: int, payload: RestaurantImageCreateRequest, db: Session = Depends(get_db)):
    r = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    if payload.is_primary:
        db.query(RestaurantImage).filter(RestaurantImage.restaurant_id == restaurant_id).update({"is_primary": False})
    img = RestaurantImage(restaurant_id=restaurant_id, **payload.model_dump())
    db.add(img)
    db.commit()
    db.refresh(img)
    return {"id": img.id, "image_url": img.image_url, "is_authorised": img.is_authorised, "is_primary": img.is_primary}


@router.post("/restaurants/{restaurant_id}/upload-image")
async def admin_upload_restaurant_image(
    restaurant_id: int,
    file: UploadFile = File(...),
    attribution: str = "Authorised upload via Admin Panel",
    db: Session = Depends(get_db),
):
    r = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTS:
        raise HTTPException(status_code=400, detail="Only .jpg, .jpeg, .png, and .webp images are allowed.")

    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image must be smaller than 5 MB.")

    filename = f"venue_{restaurant_id}_{secrets.token_hex(6)}{ext}"
    dest = UPLOADS_DIR / filename
    dest.write_bytes(content)

    db.query(RestaurantImage).filter(RestaurantImage.restaurant_id == restaurant_id).update({"is_primary": False})
    img = RestaurantImage(
        restaurant_id=restaurant_id,
        image_url=f"/uploads/{filename}",
        attribution=attribution,
        is_authorised=True,
        is_primary=True,
    )
    db.add(img)
    db.commit()
    return {"image_url": img.image_url, "message": "Authorised venue photo uploaded."}


@router.post("/restaurants/{restaurant_id}/menu-items", status_code=status.HTTP_201_CREATED)
def admin_add_menu_item(restaurant_id: int, payload: MenuItemCreateRequest, db: Session = Depends(get_db)):
    r = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found.")

    menu = None
    if payload.menu_id:
        menu = db.query(RestaurantMenu).filter(RestaurantMenu.id == payload.menu_id, RestaurantMenu.restaurant_id == restaurant_id).first()
    if not menu:
        menu = db.query(RestaurantMenu).filter(RestaurantMenu.restaurant_id == restaurant_id, RestaurantMenu.name == payload.menu_name).first()
    if not menu:
        menu = RestaurantMenu(restaurant_id=restaurant_id, name=payload.menu_name, data_source=payload.data_source)
        db.add(menu)
        db.flush()

    item = MenuItem(
        menu_id=menu.id,
        restaurant_id=restaurant_id,
        name=payload.name,
        description=payload.description,
        price=payload.price,
        is_veg=payload.is_veg,
        is_bestseller=payload.is_bestseller,
        is_combo=payload.is_combo,
        is_filling=payload.is_filling,
        is_available=payload.is_available,
        serves=payload.serves,
        tags=payload.tags,
        data_source=payload.data_source,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return serialize_menu_item(item)


@router.put("/menu-items/{item_id}")
def admin_update_menu_item(item_id: int, payload: MenuItemUpdateRequest, db: Session = Depends(get_db)):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return serialize_menu_item(item)


@router.delete("/menu-items/{item_id}")
def admin_delete_menu_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found.")
    db.delete(item)
    db.commit()
    return {"message": "Menu item deleted."}


@router.get("/deals")
def admin_list_deals(db: Session = Depends(get_db)):
    rows = db.query(StudentDeal).options(joinedload(StudentDeal.restaurant)).order_by(StudentDeal.created_at.desc()).all()
    return [serialize_deal(d, include_restaurant=True) for d in rows]


@router.post("/deals", status_code=status.HTTP_201_CREATED)
def admin_create_deal(payload: DealCreateRequest, db: Session = Depends(get_db)):
    r = db.query(Restaurant).filter(Restaurant.id == payload.restaurant_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    deal = StudentDeal(**payload.model_dump())
    db.add(deal)
    db.commit()
    db.refresh(deal)
    return serialize_deal(deal, include_restaurant=True)


@router.delete("/deals/{deal_id}")
def admin_delete_deal(deal_id: int, db: Session = Depends(get_db)):
    deal = db.query(StudentDeal).filter(StudentDeal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found.")
    db.delete(deal)
    db.commit()
    return {"message": "Deal deleted."}


@router.get("/reports")
def admin_list_reports(db: Session = Depends(get_db)):
    reps = db.query(ContentReport).order_by(ContentReport.created_at.desc()).all()
    out = []
    for rep in reps:
        post = db.query(Post).filter(Post.id == rep.post_id).first() if rep.post_id else None
        out.append({
            "id": rep.id,
            "post_id": rep.post_id,
            "post_excerpt": (post.content[:140] + "...") if post and len(post.content) > 140 else (post.content if post else None),
            "post_hidden": post.is_hidden if post else None,
            "comment_id": rep.comment_id,
            "reason": rep.reason,
            "details": rep.details,
            "status": rep.status,
            "created_at": rep.created_at.isoformat() if rep.created_at else None,
        })
    return out


@router.post("/reports/{report_id}/resolve")
def admin_resolve_report(
    report_id: int,
    payload: ReportResolveRequest,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    rep = db.query(ContentReport).filter(ContentReport.id == report_id).first()
    if not rep:
        raise HTTPException(status_code=404, detail="Report not found.")
    rep.status = payload.status
    rep.reviewed_by_id = admin_user.id
    if payload.hide_content:
        if rep.post_id:
            post = db.query(Post).filter(Post.id == rep.post_id).first()
            if post:
                post.is_hidden = True
                post.moderation_note = payload.moderation_note or "Hidden by moderator."
        if rep.comment_id:
            cm = db.query(Comment).filter(Comment.id == rep.comment_id).first()
            if cm:
                cm.is_hidden = True
    db.commit()
    return {"message": f"Report marked as {rep.status}."}


@router.get("/users")
def admin_list_users(db: Session = Depends(get_db)):
    users = db.query(User).options(joinedload(User.profile)).order_by(User.created_at.desc()).all()
    return [serialize_private_user(u) for u in users]


@router.put("/users/{user_id}")
def admin_update_user(user_id: int, payload: UserRoleUpdateRequest, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found.")
    if payload.role in ("student", "admin"):
        u.role = payload.role
    if payload.is_active is not None:
        u.is_active = payload.is_active
    db.commit()
    return serialize_private_user(u)


@router.post("/event-categories", status_code=status.HTTP_201_CREATED)
def admin_add_event_category(payload: EventCategoryCreateRequest, db: Session = Depends(get_db)):
    if db.query(EventCategory).filter(EventCategory.slug == payload.slug).first():
        raise HTTPException(status_code=400, detail="Event category slug already exists.")
    cat = EventCategory(**payload.model_dump())
    db.add(cat)
    db.commit()
    return {"id": cat.id, "slug": cat.slug, "name": cat.name}


@router.get("/mcp-logs")
def admin_mcp_logs(db: Session = Depends(get_db)):
    logs = db.query(MCPConnectionLog).order_by(MCPConnectionLog.created_at.desc()).limit(30).all()
    return [
        {
            "id": lg.id,
            "mode": lg.mode,
            "event": lg.event,
            "status": lg.status,
            "detail": lg.detail,
            "created_at": lg.created_at.isoformat() if lg.created_at else None,
        }
        for lg in logs
    ]
