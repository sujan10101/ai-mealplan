# Barik — AI Meal Planner

Barik is a full-stack AI application that generates personalized 7-day meal plans. You tell it what's in your pantry and what your health goal is — it figures out the rest.

It uses a LangChain agent to search a nutrition database, calculate your daily calorie needs, build a meal plan, and generate a shopping list for anything you're missing.

---

## How it works

```
You enter pantry items + dietary goal
            ↓
FastAPI receives the request
            ↓
LangChain agent runs with 3 tools:
  ├── calculate_daily_calories   (Harris-Benedict formula)
  ├── search_food_nutrition      (searches ChromaDB for USDA nutrition data)
  └── generate_shopping_list     (compares pantry vs what the plan needs)
            ↓
GPT-4o-mini writes the 7-day meal plan using real nutrition data
            ↓
Plan saved to PostgreSQL — viewable in History tab
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Vanilla HTML, CSS, JavaScript |
| Backend | FastAPI (Python) |
| AI Agent | LangChain + GPT-4o-mini |
| RAG / Vector Search | ChromaDB + OpenAI Embeddings |
| Database | PostgreSQL |
| ORM | SQLAlchemy |

---

## Project Structure

```
barik/
├── app/
│   ├── main.py                  # FastAPI app entry point
│   ├── config.py                # loads environment variables
│   ├── database.py              # SQLAlchemy engine + session
│   │
│   ├── models/                  # database tables
│   │   ├── user.py
│   │   └── meal_plan.py
│   │
│   ├── schemas/                 # request / response shapes (Pydantic)
│   │   ├── user_schema.py
│   │   └── meal_schema.py
│   │
│   ├── controllers/             # business logic
│   │   ├── user_controller.py
│   │   └── meal_controller.py
│   │
│   ├── routes/                  # API endpoints
│   │   ├── user_routes.py
│   │   └── meal_routes.py
│   │
│   ├── agent/                   # LangChain agent
│   │   ├── meal_agent.py
│   │   └── tools/
│   │       ├── nutrition_tool.py
│   │       ├── calorie_tool.py
│   │       └── shopping_tool.py
│   │
│   └── rag/                     # ChromaDB vector store
│       ├── vector_store.py
│       └── food_loader.py
│
├── data/
│   └── sample_foods.json        # 25 USDA-style food nutrition records
│
├── scripts/
│   └── seed_foods.py            # loads food data into ChromaDB (run once)
│
├── frontend/
│   └── index.html               # single-page frontend (no framework)
│
├── .env.example
├── requirements.txt
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- PostgreSQL running locally
- OpenAI API key — [get one here](https://platform.openai.com/api-keys)

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/barik.git
cd barik
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up environment variables

```bash
cp .env.example .env
```

Open `.env` and fill in:

```
OPENAI_API_KEY=sk-...
DATABASE_URL=postgresql://YOUR_MAC_USERNAME@localhost:5432/meal_planner
```

### 4. Create the database

```bash
psql -U YOUR_USERNAME -c "CREATE DATABASE meal_planner;" postgres
```

### 5. Seed the food database

This loads 25 foods into ChromaDB. Only needs to be run once.

```bash
python scripts/seed_foods.py
```

### 6. Start the server

```bash
uvicorn app.main:app --reload
```

### 7. Open the app

- **Frontend** — open `frontend/index.html` in your browser
- **API docs** — go to `http://localhost:8000/docs`

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/users/` | Create a user profile |
| `GET` | `/users/{id}` | Get a user by ID |
| `POST` | `/meal-plans/generate` | Generate a 7-day meal plan |
| `GET` | `/meal-plans/user/{id}` | Get all plans for a user |

### Example request

```bash
curl -X POST http://localhost:8000/meal-plans/generate \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "dietary_goal": "weight_loss",
    "pantry_items": ["chicken breast", "brown rice", "broccoli", "eggs"]
  }'
```

---

## Architecture — MVC Pattern

```
Route (routes/)          receives HTTP request
    ↓
Controller (controllers/) decides what to do
    ↓
Agent (agent/)           calls LLM + tools
    ↓
Model (models/)          saves result to PostgreSQL
    ↓
Schema (schemas/)        formats JSON response
    ↓
Route                    sends HTTP response
```

---

## RAG — How Nutrition Data Works

The 25 foods in `data/sample_foods.json` are loaded into ChromaDB as vector embeddings during setup. When a user submits pantry items, each item is converted to a vector and the most similar food documents are retrieved. Those real nutrition facts are passed to the LLM as context — preventing hallucination of calorie counts.

```
"chicken breast"  →  vector search  →  "165 cal, 31g protein..."  →  LLM uses this
```

---

## Local Network Access

To let other devices on the same WiFi access the app:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Then update the `API` variable in `frontend/index.html` to your machine's local IP:

```js
const API = "http://YOUR_LOCAL_IP:8000";
```

Find your IP with: `ipconfig getifaddr en0`
