from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.meal_schema import MealPlanRequest, MealPlanResponse
from app.controllers import meal_controller

router = APIRouter(prefix="/meal-plans", tags=["Meal Plans"])


@router.post("/generate", response_model=MealPlanResponse, status_code=201)
def generate_meal_plan(request: MealPlanRequest, db: Session = Depends(get_db)):
    """
    Generate a personalized 7-day meal plan using the AI agent.

    Send the user's dietary goal and pantry items — the agent handles the rest.
    """
    return meal_controller.create_meal_plan(db, request)


@router.get("/user/{user_id}", response_model=list[MealPlanResponse])
def get_user_meal_plans(user_id: int, db: Session = Depends(get_db)):
    """Retrieve all previously generated meal plans for a user."""
    return meal_controller.get_user_meal_plans(db, user_id)
