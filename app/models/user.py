from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from app.database import Base


# This class maps to the "users" table in PostgreSQL
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    age = Column(Integer, nullable=False)
    weight_kg = Column(Float, nullable=False)
    height_cm = Column(Float, nullable=False)

    # "weight_loss" | "muscle_gain" | "maintenance"
    dietary_goal = Column(String, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
