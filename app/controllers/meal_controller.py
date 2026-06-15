from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.meal_plan import MealPlan
from app.schemas.meal_schema import MealPlanRequest
from app.agent.meal_agent import generate_meal_plan


def create_meal_plan(db: Session, request: MealPlanRequest) -> MealPlan:
    """
    Ask the AI agent to generate a meal plan and save the result to the DB.

    Flow:
      1. Call the LangChain agent  →  get back a meal plan string
      2. Wrap it in a MealPlan model object
      3. Save to PostgreSQL
    """
    try:
        meal_plan_text = generate_meal_plan(
            dietary_goal=request.dietary_goal,
            pantry_items=request.pantry_items,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI agent error: {str(e)}")

    meal_plan = MealPlan(
        user_id=request.user_id,
        dietary_goal=request.dietary_goal,
        pantry_items=request.pantry_items,
        meal_plan_text=meal_plan_text,
    )
    db.add(meal_plan)
    db.commit()
    db.refresh(meal_plan)
    return meal_plan


def get_user_meal_plans(db: Session, user_id: int) -> list[MealPlan]:
    """Return all previously generated meal plans for a user."""
    return db.query(MealPlan).filter(MealPlan.user_id == user_id).all()
