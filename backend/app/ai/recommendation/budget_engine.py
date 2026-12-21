"""Budget-based meal & restaurant recommendation engine backed by real DB queries."""
import re
from typing import Any, Optional
from sqlalchemy.orm import Session, joinedload

from app.models.models import Location, MenuItem, Restaurant, StudentDeal


WORD_NUMBERS = {
    "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "twelve": 12,
}


def extract_budget(text: str) -> Optional[float]:
    if not text:
        return None
    normalized = text.replace(",", "")
    patterns = [
        r"(?:₹|rs\.?|inr)\s*(\d+(?:\.\d+)?)",
        r"(?:under|below|within|max|budget(?:\s+of)?|upto|up to|less than)\s*(?:₹|rs\.?|inr)?\s*(\d+(?:\.\d+)?)",
        r"(\d+(?:\.\d+)?)\s*(?:rupees|bucks|rs\b)",
    ]
    for pat in patterns:
        m = re.search(pat, normalized, re.IGNORECASE)
        if m:
            val = float(m.group(1))
            if 20 <= val <= 50000:
                return val
    return None


def extract_people_count(text: str) -> int:
    if not text:
        return 1
    m = re.search(r"(\d+)\s*(?:friends|people|persons|students|members|guests|of us|pax)", text, re.IGNORECASE)
    if m:
        return max(1, min(50, int(m.group(1))))
    for word, num in WORD_NUMBERS.items():
        if re.search(rf"\b{word}\s+(?:friends|people|persons|students|members|guests|of us)", text, re.IGNORECASE):
            return num
    return 1


def extract_veg_preference(text: str, explicit: Optional[bool] = None) -> Optional[bool]:
    if explicit is not None:
        return explicit
    low = (text or "").lower()
    if any(k in low for k in ["vegetarian", "pure veg", "veg only", "veg meal", "veg dinner", "veg food", "something vegetarian", " veg"]):
        return True
    if "non-veg" in low or "non veg" in low:
        return False
    return None


def recommend_meals_by_budget(
    db: Session,
    location_slug: str = "udaipur",
    max_budget: Optional[float] = 150,
    veg_only: Optional[bool] = None,
    query: str = "",
    people_count: int = 1,
    limit: int = 8,
) -> dict[str, Any]:
    parsed_budget = extract_budget(query) or max_budget or 150.0
    parsed_people = max(people_count, extract_people_count(query))
    per_person_budget = round(parsed_budget / parsed_people, 2) if parsed_people > 1 else parsed_budget
    parsed_veg = extract_veg_preference(query, veg_only)
    want_filling = any(w in (query or "").lower() for w in ["filling", "dinner", "lunch", "meal", "thali", "hungry"])

    loc = db.query(Location).filter(Location.slug == location_slug).first()
    if not loc:
        loc = db.query(Location).filter(Location.is_default == True).first()  # noqa: E712

    q = (
        db.query(MenuItem)
        .join(Restaurant, MenuItem.restaurant_id == Restaurant.id)
        .filter(
            Restaurant.location_id == loc.id if loc else True,
            Restaurant.is_active == True,  # noqa: E712
            MenuItem.is_available == True,  # noqa: E712
            MenuItem.price <= per_person_budget,
        )
    )
    if parsed_veg is True:
        q = q.filter(MenuItem.is_veg == True)  # noqa: E712

    items = q.order_by(MenuItem.is_filling.desc(), MenuItem.is_combo.desc(), MenuItem.price.desc()).all()

    rest_ids = {it.restaurant_id for it in items}
    restaurants = (
        db.query(Restaurant)
        .options(joinedload(Restaurant.deals))
        .filter(Restaurant.id.in_(rest_ids))
        .all()
        if rest_ids else []
    )
    rest_map = {r.id: r for r in restaurants}

    # Score & rank
    query_tokens = set(re.findall(r"[a-z]{3,}", (query or "").lower())) - {"want", "have", "find", "good", "food", "under", "with", "for", "and", "the", "near"}
    scored = []
    for it in items:
        r = rest_map.get(it.restaurant_id)
        if not r:
            continue
        score = 0.0
        reasons = []
        if it.price <= per_person_budget:
            score += 30
            reasons.append(f"Priced at ₹{int(it.price)} within your ₹{int(per_person_budget)} per-person budget")
        if want_filling and it.is_filling:
            score += 25
            reasons.append("Filling meal option suited for lunch/dinner")
        if it.is_combo:
            score += 15
            reasons.append("Combo offers stronger value per rupee")
        if it.is_bestseller:
            score += 10
            reasons.append("Highlighted item in menu listing")
        if parsed_veg is True and it.is_veg:
            score += 10
            reasons.append("Matches vegetarian preference")
        if r.is_veg_only and parsed_veg is True:
            score += 8
            reasons.append("Pure vegetarian venue")

        searchable = f"{it.name} {it.description or ''} {r.name} {r.area} {' '.join(r.cuisines or [])} {' '.join(r.tags or [])}".lower()
        hits = [t for t in query_tokens if t in searchable]
        if hits:
            score += min(25, len(hits) * 8)
            reasons.append(f"Matches keywords: {', '.join(hits[:3])}")

        # Transparent estimated charges (never hidden!)
        est_tax = round(it.price * 0.05, 2)
        est_delivery = 20.0 if r.delivery_available else 0.0
        matching_deal = next((d for d in r.deals if d.is_active and d.deal_price <= per_person_budget), None)

        scored.append((score, {
            "menu_item_id": it.id,
            "dish_name": it.name,
            "description": it.description,
            "item_price": it.price,
            "estimated_taxes": est_tax,
            "estimated_delivery_fee": est_delivery,
            "estimated_total_delivery": round(it.price + est_tax + est_delivery, 2),
            "estimated_total_dine_in": round(it.price + est_tax, 2),
            "is_veg": it.is_veg,
            "is_combo": it.is_combo,
            "is_filling": it.is_filling,
            "serves": it.serves,
            "data_source": it.data_source,
            "source_label": "Demo menu pricing (not live Swiggy menu)" if it.data_source == "demo_sample" else "Verified listing",
            "restaurant": {
                "id": r.id,
                "name": r.name,
                "area": r.area,
                "category": r.category,
                "cuisines": r.cuisines,
                "is_veg_only": r.is_veg_only,
                "delivery_available": r.delivery_available,
                "dine_in_available": r.dine_in_available,
                "data_status": r.data_status,
            },
            "deal_highlight": {
                "title": matching_deal.title,
                "deal_price": matching_deal.deal_price,
                "is_proposed_partner_offer": matching_deal.is_proposed_partner_offer,
                "source_label": matching_deal.source_label,
            } if matching_deal else None,
            "reasons": reasons,
            "remaining_from_budget": round(per_person_budget - it.price, 2),
        }))

    scored.sort(key=lambda pair: (-pair[0], pair[1]["item_price"]))
    results = [pair[1] for pair in scored[:limit]]

    return {
        "location": loc.city if loc else location_slug,
        "parsed_intent": {
            "total_budget": parsed_budget,
            "people_count": parsed_people,
            "per_person_budget": per_person_budget,
            "veg_only": parsed_veg,
            "filling_preferred": want_filling,
        },
        "count": len(results),
        "recommendations": results,
        "pricing_note": (
            "Item prices and proposed student deals are clearly separated from estimated taxes & delivery charges. "
            "In DEMO MODE, menu prices come from labelled sample records rather than live Swiggy ordering prices."
        ),
    }
