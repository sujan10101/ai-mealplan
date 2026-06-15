from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
from app.routes import user_routes, meal_routes

# Create all tables in the database on startup (if they don't exist yet)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Meal Planner",
    description="Personalized weekly meal plans powered by LangChain + RAG",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route groups — each router handles its own URL prefix
app.include_router(user_routes.router)
app.include_router(meal_routes.router)


@app.get("/")
def home():
    return {"message": "AI Meal Planner API is running!"}
