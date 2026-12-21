"""Student Savers deals and affordability bucket routes."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from app.database.session import get_db
from app.models.models import Location, Restaurant, StudentDeal
from app.services.serializers import serialize_deal

router = APIRouter(prefix="/deals", tags=["Student Savers"])


@router.get("")
def list_deals(
    location: str = Query(default="udaipur"),
    deal_type: Optional[str] = Query(default=None),
    max_price: Optional[float] = Query(default=None, ge=0),
    veg_only: Optional[bool] = Query(default=None),
    db: Session = Depends(get_db),
):
    loc = db.query(Location).filter(Location.slug == location).first()
    q = (
        db.query(StudentDeal)
        .join(Restaurant, StudentDeal.restaurant_id == Restaurant.id)
        .options(joinedload(StudentDeal.restaurant))
        .filter(
            StudentDeal.is_active == True,  # noqa: E712
            Restaurant.is_active == True,  # noqa: E712
        )
    )
    if loc:
        q = q.filter(Restaurant.location_id == loc.id)
    if deal_type and deal_type != "all":
        if deal_type == "under_99":
            q = q.filter(StudentDeal.deal_price <= 99)
        elif deal_type == "under_149":
            q = q.filter(StudentDeal.deal_price <= 149)
        elif deal_type == "under_199":
            q = q.filter(StudentDeal.deal_price <= 199)
        elif deal_type == "veg_special":
            q = q.filter(StudentDeal.is_veg == True)  # noqa: E712
        else:
            q = q.filter(StudentDeal.deal_type == deal_type)
    if max_price is not None:
        q = q.filter(StudentDeal.deal_price <= max_price)
    if veg_only:
        q = q.filter(StudentDeal.is_veg == True)  # noqa: E712

    deals = q.order_by(StudentDeal.deal_price.asc()).all()
    return {
        "location": loc.city if loc else location,
        "count": len(deals),
        "disclaimer": (
            "Deals shown in prototype mode are clearly labelled proposed student offers / demo menu pricing. "
            "No live discount is guaranteed unless confirmed via verified Swiggy MCP."
        ),
        "deals": [serialize_deal(d, include_restaurant=True) for d in deals],
    }
