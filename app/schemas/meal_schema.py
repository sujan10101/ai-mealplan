from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional


# Shape of data the CLIENT sends to request a meal plan
class MealPlanRequest(BaseModel):
    user_id: int
    dietary_goal: str           # "weight_loss" | "muscle_gain" | "maintenance"
    pantry_items: List[str]     # e.g. ["chicken breast", "rice", "broccoli"]


# Shape of data the SERVER sends back after generating a meal plan
class MealPlanResponse(BaseModel):
    id: int
    user_id: int
    dietary_goal: str
    pantry_items: List[str]
    meal_plan_text: str
    shopping_list: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
