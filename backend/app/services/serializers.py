"""Privacy-safe serializers converting SQLAlchemy models to JSON dicts."""
from typing import Any, Optional
from app.models.models import (
    Comment,
    Community,
    Event,
    EventParticipant,
    MenuItem,
    Post,
    Restaurant,
    StudentDeal,
    User,
)


def serialize_public_user(user: Optional[User]) -> Optional[dict[str, Any]]:
    """Never expose email, password_hash, or private metadata in public payloads."""
    if not user:
        return None
    p = user.profile
    return {
        "id": user.id,
        "full_name": p.full_name if p else "Student",
        "handle": p.handle if p else None,
        "avatar_url": p.avatar_url if p else None,
        "college_name": p.college.short_name if (p and p.college and p.show_college_publicly) else None,
        "course": p.course if p else None,
        "year": p.year if p else None,
        "dietary_preference": p.dietary_preference if p else "any",
        "is_student_verified": p.is_student_verified if p else False,
    }


def serialize_private_user(user: User) -> dict[str, Any]:
    p = user.profile
    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "profile": {
            "full_name": p.full_name if p else "",
            "handle": p.handle if p else None,
            "avatar_url": p.avatar_url if p else None,
            "college_id": p.college_id if p else None,
            "college_name": p.college.short_name if (p and p.college) else None,
            "college_city": p.college.city if (p and p.college) else None,
            "discovery_location_id": p.discovery_location_id if p else None,
            "discovery_location_slug": p.discovery_location.slug if (p and p.discovery_location) else "udaipur",
            "discovery_location_city": p.discovery_location.city if (p and p.discovery_location) else "Udaipur",
            "course": p.course if p else None,
            "year": p.year if p else None,
            "bio": p.bio if p else None,
            "dietary_preference": p.dietary_preference if p else "any",
            "budget_preference": p.budget_preference if p else 150,
            "food_preferences": p.food_preferences if (p and p.food_preferences) else [],
            "interests": p.interests if (p and p.interests) else [],
            "is_student_verified": p.is_student_verified if p else False,
            "show_college_publicly": p.show_college_publicly if p else True,
        } if p else None,
    }


def serialize_deal(deal: StudentDeal, include_restaurant: bool = False) -> dict[str, Any]:
    data = {
        "id": deal.id,
        "restaurant_id": deal.restaurant_id,
        "title": deal.title,
        "description": deal.description,
        "deal_type": deal.deal_type,
        "original_price": deal.original_price,
        "deal_price": deal.deal_price,
        "estimated_charges": deal.estimated_charges,
        "estimated_total": round(deal.deal_price + deal.estimated_charges, 2),
        "is_veg": deal.is_veg,
        "requires_student_verification": deal.requires_student_verification,
        "is_proposed_partner_offer": deal.is_proposed_partner_offer,
        "promo_code": deal.promo_code,
        "is_active": deal.is_active,
        "source_label": deal.source_label,
    }
    if include_restaurant and deal.restaurant:
        data["restaurant"] = {
            "id": deal.restaurant.id,
            "name": deal.restaurant.name,
            "area": deal.restaurant.area,
            "category": deal.restaurant.category,
            "cuisines": deal.restaurant.cuisines,
            "is_veg_only": deal.restaurant.is_veg_only,
        }
    return data


def serialize_menu_item(item: MenuItem) -> dict[str, Any]:
    return {
        "id": item.id,
        "menu_id": item.menu_id,
        "restaurant_id": item.restaurant_id,
        "name": item.name,
        "description": item.description,
        "price": item.price,
        "is_veg": item.is_veg,
        "is_bestseller": item.is_bestseller,
        "is_combo": item.is_combo,
        "is_filling": item.is_filling,
        "is_available": item.is_available,
        "serves": item.serves,
        "tags": item.tags or [],
        "data_source": item.data_source,
    }


def serialize_restaurant(
    r: Restaurant,
    saved_ids: Optional[set[int]] = None,
    include_menus: bool = False,
) -> dict[str, Any]:
    images = [
        {
            "id": img.id,
            "image_url": img.image_url,
            "caption": img.caption,
            "attribution": img.attribution,
            "is_authorised": img.is_authorised,
            "is_primary": img.is_primary,
        }
        for img in (r.images or [])
    ]
    primary_img = next((i["image_url"] for i in images if i["is_primary"]), None) or (
        images[0]["image_url"] if images else None
    )

    lowest_price = None
    menu_payload = []
    if r.menus:
        all_prices = [it.price for m in r.menus for it in (m.items or []) if it.is_available]
        if all_prices:
            lowest_price = min(all_prices)
        if include_menus:
            for m in sorted(r.menus, key=lambda x: x.sort_order):
                menu_payload.append({
                    "id": m.id,
                    "name": m.name,
                    "description": m.description,
                    "data_source": m.data_source,
                    "items": [serialize_menu_item(it) for it in (m.items or [])],
                })

    data = {
        "id": r.id,
        "slug": r.slug,
        "location_id": r.location_id,
        "city": r.location.city if r.location else None,
        "location_slug": r.location.slug if r.location else None,
        "name": r.name,
        "category": r.category,
        "cuisines": r.cuisines or [],
        "description": r.description,
        "address": r.address,
        "area": r.area,
        "latitude": r.latitude,
        "longitude": r.longitude,
        "phone": r.phone,
        "website": r.website,
        "price_for_two": r.price_for_two,
        "price_tier": r.price_tier,
        "price_range_label": r.price_range_label,
        "lowest_demo_item_price": lowest_price,
        "is_veg_only": r.is_veg_only,
        "has_veg_options": r.has_veg_options,
        "rating": r.rating if r.rating_verified else None,
        "rating_source": r.rating_source if r.rating_verified else None,
        "rating_verified": r.rating_verified,
        "operating_hours": r.operating_hours if r.hours_verified else None,
        "hours_verified": r.hours_verified,
        "is_open_now": r.is_open_now,
        "delivery_available": r.delivery_available,
        "dine_in_available": r.dine_in_available,
        "swiggy_order_url": r.swiggy_order_url,
        "tags": r.tags or [],
        "source": r.source,
        "data_status": r.data_status,
        "is_verified": r.is_verified,
        "is_active": r.is_active,
        "is_featured": r.is_featured,
        "last_verified_at": r.last_verified_at.isoformat() if r.last_verified_at else None,
        "primary_image_url": primary_img,
        "images": images,
        "is_saved": (r.id in saved_ids) if saved_ids is not None else False,
        "deals": [serialize_deal(d) for d in (r.deals or []) if d.is_active],
    }
    if include_menus:
        data["menus"] = menu_payload
    return data


def serialize_event(
    ev: Event,
    current_user_id: Optional[int] = None,
    include_details: bool = False,
) -> dict[str, Any]:
    active_participants = [p for p in (ev.participants or []) if p.rsvp_status in ("going", "maybe")]
    my_rsvp = None
    if current_user_id is not None:
        mine = next((p for p in (ev.participants or []) if p.user_id == current_user_id), None)
        if mine:
            my_rsvp = mine.rsvp_status

    data = {
        "id": ev.id,
        "invite_code": ev.invite_code,
        "title": ev.title,
        "category": ev.category,
        "description": ev.description,
        "event_date": ev.event_date,
        "event_time": ev.event_time,
        "location_text": ev.location_text,
        "city_name": ev.city_location.city if ev.city_location else None,
        "college_name": ev.college.short_name if ev.college else None,
        "organiser_id": ev.organiser_id,
        "organiser": serialize_public_user(ev.organiser),
        "selected_restaurant_id": ev.selected_restaurant_id,
        "selected_restaurant": {
            "id": ev.selected_restaurant.id,
            "name": ev.selected_restaurant.name,
            "area": ev.selected_restaurant.area,
            "category": ev.selected_restaurant.category,
            "price_for_two": ev.selected_restaurant.price_for_two,
        } if ev.selected_restaurant else None,
        "expected_participants": ev.expected_participants,
        "participants_count": len(active_participants),
        "total_budget": ev.total_budget,
        "per_person_budget": ev.per_person_budget,
        "veg_requirement": ev.veg_requirement,
        "food_preferences": ev.food_preferences or [],
        "restaurant_preference": ev.restaurant_preference,
        "visibility": ev.visibility,
        "cover_image_url": ev.cover_image_url,
        "status": ev.status,
        "my_rsvp": my_rsvp,
        "is_organiser": current_user_id == ev.organiser_id if current_user_id else False,
        "created_at": ev.created_at.isoformat() if ev.created_at else None,
    }
    if include_details:
        data["participants"] = [
            {
                "id": p.id,
                "user": serialize_public_user(p.user),
                "rsvp_status": p.rsvp_status,
                "dietary_note": p.dietary_note,
                "joined_at": p.joined_at.isoformat() if p.joined_at else None,
            }
            for p in (ev.participants or [])
        ]
        data["food_votes"] = [
            {
                "id": v.id,
                "menu_item_id": v.menu_item_id,
                "dish_name": v.dish_name,
                "estimated_price": v.estimated_price,
                "quantity": v.quantity,
                "user": serialize_public_user(v.user),
            }
            for v in (ev.food_votes or [])
        ]
    return data


def serialize_community(c: Community, member_ids: Optional[set[int]] = None, joined_ids: Optional[set[int]] = None) -> dict[str, Any]:
    return {
        "id": c.id,
        "slug": c.slug,
        "name": c.name,
        "category": c.category,
        "description": c.description,
        "college_name": c.college.short_name if c.college else None,
        "college_city": c.college.city if c.college else None,
        "icon": c.icon,
        "is_private": c.is_private,
        "member_count": len(c.memberships or []),
        "post_count": len([p for p in (c.posts or []) if not p.is_hidden]),
        "is_joined": (c.id in joined_ids) if joined_ids is not None else False,
    }


def serialize_comment(cm: Comment) -> dict[str, Any]:
    return {
        "id": cm.id,
        "post_id": cm.post_id,
        "author": serialize_public_user(cm.author),
        "content": cm.content,
        "created_at": cm.created_at.isoformat() if cm.created_at else None,
    }


def serialize_post(
    post: Post,
    current_user_id: Optional[int] = None,
    saved_post_ids: Optional[set[int]] = None,
) -> dict[str, Any]:
    visible_comments = [c for c in (post.comments or []) if not c.is_hidden]
    likes = post.likes or []
    is_liked = any(lk.user_id == current_user_id for lk in likes) if current_user_id else False
    return {
        "id": post.id,
        "community_id": post.community_id,
        "community_name": post.community.name if post.community else None,
        "community_slug": post.community.slug if post.community else None,
        "author": serialize_public_user(post.author),
        "post_type": post.post_type,
        "title": post.title,
        "content": post.content,
        "image_url": post.image_url,
        "tags": post.tags or [],
        "restaurant": {
            "id": post.restaurant.id,
            "name": post.restaurant.name,
            "area": post.restaurant.area,
            "category": post.restaurant.category,
        } if post.restaurant else None,
        "event": {
            "id": post.event.id,
            "title": post.event.title,
            "event_date": post.event.event_date,
            "category": post.event.category,
        } if post.event else None,
        "like_count": len(likes),
        "comment_count": len(visible_comments),
        "is_liked": is_liked,
        "is_saved": (post.id in saved_post_ids) if saved_post_ids is not None else False,
        "is_hidden": post.is_hidden,
        "comments": [serialize_comment(c) for c in sorted(visible_comments, key=lambda x: x.created_at)],
        "created_at": post.created_at.isoformat() if post.created_at else None,
    }
