"""BiteMate AI Assistant — intent detection, parameter extraction,
grounded DB retrieval, comparison, and event planning suggestions.
"""
import json
from typing import Any, Optional
from sqlalchemy.orm import Session, joinedload

from app.ai.bitemate.llm_client import generate_with_llm
from app.ai.recommendation.budget_engine import (
    extract_budget,
    extract_people_count,
    extract_veg_preference,
    recommend_meals_by_budget,
)
from app.integrations.swiggy_mcp.service import mcp_service
from app.models.models import Location, Restaurant


def detect_intent(text: str) -> str:
    low = text.lower()
    if any(k in low for k in ["compare", "versus", " vs "]):
        return "compare_restaurants"
    if any(k in low for k in ["birthday", "party", "farewell", "celebration"]):
        return "event_planning"
    if any(k in low for k in ["hostel dinner", "group dinner", "organise", "organize", "plan a"]):
        return "event_planning"
    if any(k in low for k in ["quiet cafe", "study", "coffee", "cafe", "café", "hangout"]):
        return "find_cafe"
    if extract_budget(text) is not None or any(k in low for k in ["affordable", "cheap", "budget", "under"]):
        return "budget_meal"
    if any(k in low for k in ["vegetarian", "pure veg", "veg"]):
        return "veg_recommendation"
    return "general_discovery"


def detect_location_override(text: str, default_slug: str) -> str:
    low = text.lower()
    if "indore" in low or "mpstme" in low or "super corridor" in low or "near my college" in low:
        return "indore"
    if "udaipur" in low or "fateh sagar" in low or "pichola" in low or "surajpole" in low:
        return "udaipur"
    return default_slug


async def process_bitemate_message(
    db: Session,
    message: str,
    location_slug: str = "udaipur",
    veg_only: Optional[bool] = None,
    budget_hint: Optional[float] = None,
) -> dict[str, Any]:
    intent = detect_intent(message)
    effective_loc_slug = detect_location_override(message, location_slug)
    budget = extract_budget(message) or budget_hint
    people = extract_people_count(message)
    parsed_veg = extract_veg_preference(message, veg_only)
    low = message.lower()

    loc = db.query(Location).filter(Location.slug == effective_loc_slug).first()
    if not loc:
        loc = db.query(Location).filter(Location.is_default == True).first()  # noqa: E712

    all_restaurants = (
        db.query(Restaurant)
        .options(joinedload(Restaurant.menus))
        .filter(
            Restaurant.location_id == loc.id if loc else True,
            Restaurant.is_active == True,  # noqa: E712
        )
        .all()
    )

    recommended_restaurants: list[dict[str, Any]] = []
    recommended_dishes: list[dict[str, Any]] = []
    comparison_table: list[dict[str, Any]] = []
    event_suggestion: Optional[dict[str, Any]] = None
    disclaimer = (
        "Venue names & areas are from public listings. Menu prices and student offers are clearly labelled DEMO data "
        "(connect Swiggy OAuth 2.1 for live Swiggy MCP prices/availability)."
        if not mcp_service.get_status()["is_live"]
        else "Grounded in connected LIVE Swiggy MCP context."
    )

    # 1. Budget meal intent
    if intent in ("budget_meal", "veg_recommendation") and not ("compare" in low):
        rec = recommend_meals_by_budget(
            db=db,
            location_slug=loc.slug if loc else "udaipur",
            max_budget=budget or 150,
            veg_only=parsed_veg,
            query=message,
            people_count=people,
            limit=5,
        )
        recommended_dishes = rec["recommendations"]
        seen = set()
        for d in recommended_dishes:
            r = d["restaurant"]
            if r["id"] not in seen:
                seen.add(r["id"])
                recommended_restaurants.append({
                    **r,
                    "reason": "; ".join(d["reasons"][:2]),
                })

        if recommended_dishes:
            lines = [
                f"Here are the best matches in **{loc.city}**"
                + (f" under **₹{int(rec['parsed_intent']['per_person_budget'])}/person**" if rec["parsed_intent"]["per_person_budget"] else "")
                + (" (vegetarian)" if parsed_veg else "")
                + ":\n"
            ]
            for d in recommended_dishes[:4]:
                lines.append(
                    f"- **{d['dish_name']}** at **{d['restaurant']['name']}** ({d['restaurant']['area']}) — "
                    f"₹{int(d['item_price'])} *(demo item price; ~₹{int(d['estimated_taxes'])} tax"
                    + (f" + ~₹{int(d['estimated_delivery_fee'])} est. delivery" if d["estimated_delivery_fee"] else "")
                    + ")* — " + "; ".join(d["reasons"][:2])
                )
            lines.append("\n_Note: Live availability, ratings, and operating hours are only shown when verified via Swiggy MCP._")
            reply_text = "\n".join(lines)
        else:
            reply_text = (
                f"I checked our current **{loc.city}** catalogue, and I couldn't find items matching "
                f"that exact filter (budget ₹{int(budget or 150)}/person"
                + (", vegetarian" if parsed_veg else "")
                + "). Try increasing the budget slightly or switching cities!"
            )

    # 2. Cafe discovery intent
    elif intent == "find_cafe":
        wants_quiet = any(k in low for k in ["quiet", "study", "work", "read", "peaceful"])
        cafes = [
            r for r in all_restaurants
            if r.category in ("Cafe", "Bakery") or "cafe" in [t.lower() for t in (r.tags or [])]
        ]
        if wants_quiet:
            cafes.sort(key=lambda r: (
                0 if "study-friendly" in (r.tags or []) or "quiet" in (r.tags or []) else 1,
                r.price_for_two or 9999,
            ))
        elif people >= 4:
            cafes.sort(key=lambda r: (
                0 if "friends-hangout" in (r.tags or []) or "group-friendly" in (r.tags or []) else 1,
                r.price_for_two or 9999,
            ))
        else:
            cafes.sort(key=lambda r: r.price_for_two or 9999)

        top = cafes[:4]
        for r in top:
            reason_parts = [f"Located in {r.area}"]
            if wants_quiet and "study-friendly" in (r.tags or []):
                reason_parts.append("tagged study-friendly")
            if r.price_range_label:
                reason_parts.append(r.price_range_label)
            if r.has_veg_options:
                reason_parts.append("veg options listed")
            recommended_restaurants.append({
                "id": r.id,
                "name": r.name,
                "area": r.area,
                "category": r.category,
                "cuisines": r.cuisines,
                "is_veg_only": r.is_veg_only,
                "price_for_two": r.price_for_two,
                "reason": " · ".join(reason_parts),
            })

        lines = [f"Here are great **{'study-friendly ' if wants_quiet else ''}cafés & bakeries in {loc.city}**" + (f" for **{people} friends**" if people > 1 else "") + ":\n"]
        for r in recommended_restaurants:
            lines.append(f"- **{r['name']}** ({r['area']}) — {r['reason']}")
        lines.append("\n_Tip: I don't have live seat availability or verified Wi-Fi speed data right now, so call ahead for large groups._")
        reply_text = "\n".join(lines)

    # 3. Event planning (birthday, hostel dinner, farewell, etc.)
    elif intent == "event_planning":
        group_size = people if people > 1 else 6
        total_b = budget or (group_size * 250)
        per_head = round(total_b / group_size, 2)
        is_bday = "birthday" in low or "cake" in low

        candidates = []
        for r in all_restaurants:
            est_per_person = (r.price_for_two / 2) if r.price_for_two else 250
            if parsed_veg is True and not r.has_veg_options:
                continue
            if est_per_person <= per_head * 1.25 or (is_bday and r.category == "Bakery"):
                candidates.append((abs(est_per_person - per_head), r))
        candidates.sort(key=lambda pair: pair[0])
        top = [r for _, r in candidates[:4]]

        for r in top:
            est_pp = int(r.price_for_two / 2) if r.price_for_two else None
            recommended_restaurants.append({
                "id": r.id,
                "name": r.name,
                "area": r.area,
                "category": r.category,
                "cuisines": r.cuisines,
                "is_veg_only": r.is_veg_only,
                "price_for_two": r.price_for_two,
                "reason": (
                    f"Est. ~₹{est_pp}/person vs ₹{int(per_head)} budget" if est_pp else f"{r.category} in {r.area}"
                ),
            })

        event_suggestion = {
            "suggested_title": "Birthday Celebration Plan" if is_bday else "Group Dining Plan",
            "category": "birthday" if is_bday else ("hostel_dinner" if "hostel" in low else "friends_gathering"),
            "expected_participants": group_size,
            "total_budget": total_b,
            "per_person_budget": per_head,
            "veg_requirement": "veg_only" if parsed_veg else "mixed",
            "city": loc.city if loc else "Udaipur",
        }
        lines = [
            f"Let's plan this together! For **{group_size} people** with a total budget of **₹{int(total_b)}** (**~₹{int(per_head)}/person**) in **{loc.city}**:\n"
        ]
        for r in recommended_restaurants:
            lines.append(f"- **{r['name']}** ({r['area']}, {r['category']}) — {r['reason']}")
        if is_bday:
            lines.append("\n**Pro tip:** Split a dinner thali/meal spot (~₹150–₹200/head) + pick a mini cake from **15 A.D. Bakery** or **94 Patisserie & Bakery** (demo cake pricing) so everyone stays within budget!")
        lines.append("\nUse **Plan With Friends → Create Event** to generate a shareable invite link, collect RSVPs, and vote on dishes.")
        reply_text = "\n".join(lines)

    # 4. Comparison intent
    elif intent == "compare_restaurants":
        budget_friendly = sorted(all_restaurants, key=lambda r: r.price_for_two or 9999)[:3]
        for r in budget_friendly:
            item_count = sum(len(m.items) for m in r.menus)
            prices = [it.price for m in r.menus for it in m.items]
            min_p = int(min(prices)) if prices else None
            max_p = int(max(prices)) if prices else None
            comparison_table.append({
                "id": r.id,
                "name": r.name,
                "area": r.area,
                "category": r.category,
                "price_for_two": r.price_for_two,
                "menu_items_count": item_count,
                "demo_item_range": f"₹{min_p}–₹{max_p}" if min_p is not None else "Not available",
                "is_veg_only": r.is_veg_only,
                "delivery_available": r.delivery_available,
            })
            recommended_restaurants.append({
                "id": r.id,
                "name": r.name,
                "area": r.area,
                "category": r.category,
                "cuisines": r.cuisines,
                "is_veg_only": r.is_veg_only,
                "reason": f"Est. ₹{r.price_for_two} for two · Demo menu {f'₹{min_p}–₹{max_p}' if min_p else 'N/A'}",
            })
        lines = [f"Here is a quick side-by-side comparison of **3 student-friendly spots in {loc.city}**:\n"]
        for c in comparison_table:
            lines.append(
                f"- **{c['name']}** ({c['area']}) | Est. for two: ₹{c['price_for_two'] or 'N/A'} | "
                f"Demo items: {c['demo_item_range']} ({c['menu_items_count']} items) | "
                f"{'Pure Veg' if c['is_veg_only'] else 'Veg Options'} | "
                f"Delivery listed: {'Yes' if c['delivery_available'] else 'Dine-in only'}"
            )
        lines.append("\n_Ratings and real-time wait times are omitted where unverified._")
        reply_text = "\n".join(lines)

    # 5. General discovery
    else:
        filtered = [r for r in all_restaurants if (not parsed_veg or r.has_veg_options)]
        filtered.sort(key=lambda r: (0 if r.is_featured else 1, r.price_for_two or 9999))
        top = filtered[:4]
        for r in top:
            recommended_restaurants.append({
                "id": r.id,
                "name": r.name,
                "area": r.area,
                "category": r.category,
                "cuisines": r.cuisines,
                "is_veg_only": r.is_veg_only,
                "price_for_two": r.price_for_two,
                "reason": f"{r.category} in {r.area} · {', '.join((r.cuisines or [])[:3])}",
            })
        lines = [f"Here are top picks in **{loc.city}** from our curated catalogue:\n"]
        for r in recommended_restaurants:
            lines.append(f"- **{r['name']}** ({r['area']}) — {r['reason']}")
        lines.append("\nAsk me things like _\"Find vegetarian food under ₹150\"_ or _\"Plan a birthday dinner for ₹2,000\"_!")
        reply_text = "\n".join(lines)

    # Optional server-side LLM refinement using STRICT retrieved context
    context_json = json.dumps({
        "location": loc.city if loc else effective_loc_slug,
        "intent": intent,
        "restaurants": recommended_restaurants,
        "dishes": [
            {
                "name": d["dish_name"],
                "restaurant": d["restaurant"]["name"],
                "price": d["item_price"],
                "est_tax": d["estimated_taxes"],
                "est_delivery": d["estimated_delivery_fee"],
                "reasons": d["reasons"],
            }
            for d in recommended_dishes[:5]
        ],
        "comparison": comparison_table,
        "event_suggestion": event_suggestion,
    }, ensure_ascii=False)

    llm_text, engine_used = await generate_with_llm(message, context_json)
    final_reply = llm_text if llm_text else reply_text

    return {
        "reply": final_reply,
        "intent": intent,
        "engine": engine_used,
        "location_used": loc.city if loc else effective_loc_slug,
        "source_mode": mcp_service.get_status()["effective_mode"],
        "extracted_params": {
            "budget": budget,
            "people_count": people,
            "veg_only": parsed_veg,
        },
        "recommended_restaurants": recommended_restaurants,
        "recommended_dishes": recommended_dishes,
        "comparison": comparison_table,
        "event_suggestion": event_suggestion,
        "disclaimer": disclaimer,
    }
