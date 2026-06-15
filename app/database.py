from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import settings

# Engine = the actual connection to the database
engine = create_engine(settings.DATABASE_URL)

# SessionLocal = a factory that creates new database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# All our SQLAlchemy models will inherit from this Base class
class Base(DeclarativeBase):
    pass


# FastAPI dependency — gives each request its own DB session, then closes it
def get_db():
    db = SessionLocal()
    try:
        yield db       # hand the session to the route handler
    finally:
        db.close()     # always close, even if an error occurred
