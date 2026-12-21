"""Budget-based meal recommendation engine endpoint."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai.recommendation.budget_engine import recommend_meals_by_budget
from app.database.session import get_db
from app.schemas.schemas import BudgetRecommendationRequest

router = APIRouter(prefix="/recommendations", tags=["Affordability Engine"])


@router.post("/budget")
def get_budget_recommendations(
    payload: BudgetRecommendationRequest,
    db: Session = Depends(get_db),
):
    return recommend_meals_by_budget(
        db=db,
        location_slug=payload.location_slug,
        max_budget=payload.max_budget,
        veg_only=payload.veg_only,
        query=payload.query,
        people_count=payload.people_count,
        limit=payload.limit,
    )
