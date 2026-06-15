from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.user import User
from app.schemas.user_schema import UserCreate


def create_user(db: Session, user_data: UserCreate) -> User:
    """Save a new user to the database."""
    # Prevent duplicate accounts
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(**user_data.model_dump())
    db.add(user)
    db.commit()
    db.refresh(user)   # reload from DB so we get the auto-generated id & created_at
    return user


def get_user(db: Session, user_id: int) -> User:
    """Fetch one user by ID, or raise a 404 if they don't exist."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def get_all_users(db: Session) -> list[User]:
    """Return every user in the database."""
    return db.query(User).all()
