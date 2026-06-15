from sqlalchemy import Column, Integer, String, Text, JSON, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


# This class maps to the "meal_plans" table in PostgreSQL
class MealPlan(Base):
    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    dietary_goal = Column(String, nullable=False)
    pantry_items = Column(JSON, nullable=False)       # list of ingredients the user has
    meal_plan_text = Column(Text, nullable=False)     # full AI-generated meal plan
    shopping_list = Column(Text, nullable=True)       # items the user still needs to buy

    created_at = Column(DateTime(timezone=True), server_default=func.now())
