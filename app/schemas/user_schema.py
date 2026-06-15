from pydantic import BaseModel
from datetime import datetime


# Shape of data the CLIENT sends when creating a user
class UserCreate(BaseModel):
    name: str
    email: str
    age: int
    weight_kg: float
    height_cm: float
    dietary_goal: str   # "weight_loss" | "muscle_gain" | "maintenance"


# Shape of data the SERVER sends back to the client
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: int
    weight_kg: float
    height_cm: float
    dietary_goal: str
    created_at: datetime

    # Allows Pydantic to read data from a SQLAlchemy model object
    model_config = {"from_attributes": True}
