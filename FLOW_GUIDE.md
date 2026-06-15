# Barik — How Everything Works
### A beginner's flow guide based on real questions asked during development

---

## Table of Contents

1. [What is Uvicorn? Is it like Maven?](#1-what-is-uvicorn-is-it-like-maven)
2. [Complete flow — button click to response on screen](#2-complete-flow--button-click-to-response-on-screen)
3. [Does dietary goal go through RAG?](#3-does-dietary-goal-go-through-rag)
4. [How do pantry items travel through the system?](#4-how-do-pantry-items-travel-through-the-system)
5. [How does RAG work — what is stored vs what is searched?](#5-how-does-rag-work--what-is-stored-vs-what-is-searched)
6. [How does the RAG result get into the LLM's answer?](#6-how-does-the-rag-result-get-into-the-llms-answer)
7. [What does the agent tool loop look like?](#7-what-does-the-agent-tool-loop-look-like)
8. [Is the AI response saved to the database?](#8-is-the-ai-response-saved-to-the-database)

---

## 1. What is Uvicorn? Is it like Maven?

**Short answer:** Uvicorn is NOT like Maven. It is like Embedded Tomcat.

If you know Spring Boot, here is the direct comparison:

```
Spring Boot world          Barik world
─────────────────          ───────────
pom.xml               →   requirements.txt
mvn install           →   pip install -r requirements.txt
mvn spring-boot:run   →   uvicorn app.main:app --reload
Embedded Tomcat       →   Uvicorn  (the HTTP server)
application.properties→   .env file
@RestController       →   @router.get() / @router.post()
@Service              →   controllers/
@Repository           →   SQLAlchemy session + models/
@Entity               →   SQLAlchemy Base model class
DTO                   →   Pydantic schema
@Autowired / IoC      →   Depends(get_db)
JPA / Hibernate       →   SQLAlchemy ORM
```

**Why Uvicorn specifically?**
FastAPI is built on ASGI (Asynchronous Server Gateway Interface).
Flask and Django use the older WSGI standard.
Uvicorn is an ASGI server — the fastest and most popular for Python.

```
FastAPI  =  the chef   (knows how to handle requests, contains your logic)
Uvicorn  =  the waiter (opens port 8000, listens for HTTP, hands to FastAPI)
```

**File:** `app/main.py` is where FastAPI is created.
**Command:** `uvicorn app.main:app --reload` means:
  - `app.main` → go into app/ folder, open main.py
  - `:app`     → find the variable named `app` (the FastAPI instance)
  - `--reload` → restart automatically when you save a file (dev only)

---

## 2. Complete flow — button click to response on screen

This is the full journey of one request when a user clicks "Generate 7-Day Plan".

```
BROWSER  frontend/index.html
  User fills pantry items and clicks the button
  JavaScript builds a JSON object:
    { user_id: 1, dietary_goal: "weight_loss", pantry_items: ["chicken breast"] }
  fetch() sends:  POST http://localhost:8000/meal-plans/generate
         ↓
─────────────────────────────────────────
UVICORN  (receives the HTTP request)
  Opens port 8000, hands the request to FastAPI
         ↓
─────────────────────────────────────────
FASTAPI  app/main.py
  CORS middleware checks the browser is allowed
  Finds the matching route
         ↓
─────────────────────────────────────────
ROUTE  app/routes/meal_routes.py
  @router.post("/meal-plans/generate")
  Pydantic reads the JSON body → validates it matches MealPlanRequest schema
  If invalid → returns 422 error immediately
  If valid   → calls the controller
         ↓
─────────────────────────────────────────
CONTROLLER  app/controllers/meal_controller.py
  create_meal_plan(db, request)
  Calls the AI agent to generate the plan
         ↓
─────────────────────────────────────────
AGENT  app/agent/meal_agent.py
  Creates ChatOpenAI (gpt-4o-mini)
  Loads 3 tools and sends user message to the LLM
         ↓
─────────────────────────────────────────
TOOLS  (agent calls these one by one)
  calorie_tool.py      → calculates daily calorie target (pure math)
  nutrition_tool.py    → searches ChromaDB for pantry item nutrition (RAG)
  shopping_tool.py     → compares pantry vs needed ingredients
         ↓
─────────────────────────────────────────
LLM  (OpenAI gpt-4o-mini)
  Reads all tool results
  Writes the final 7-day meal plan text
         ↓
─────────────────────────────────────────
CONTROLLER  app/controllers/meal_controller.py  (back here)
  Receives the meal plan text from the agent
  Creates a MealPlan object and saves to PostgreSQL
         ↓
─────────────────────────────────────────
PYDANTIC  app/schemas/meal_schema.py
  Converts the SQLAlchemy MealPlan object → JSON
  { id: 1, meal_plan_text: "Day 1...", ... }
         ↓
FASTAPI sends HTTP 201 response
         ↓
─────────────────────────────────────────
BROWSER  frontend/index.html
  fetch() receives the JSON response
  JavaScript displays meal_plan_text on screen
```

---

## 3. Does dietary goal go through RAG?

**No. Dietary goal goes straight to the LLM as plain text.**

```
dietary_goal = "weight_loss"
      ↓
Pasted directly into the user message in meal_agent.py:
  "My dietary goal : weight_loss"
      ↓
Sent as text to the LLM — no ChromaDB involved
```

**Why not?**
RAG is only needed when the LLM might not know or might hallucinate the answer.

The LLM already knows from its training:
- What "weight_loss" means → eat fewer calories
- What "muscle_gain" means → eat more protein

But it does NOT reliably know:
- Exact calories in 100g of chicken breast
- Exact protein content of brown rice

That is why pantry items go through RAG — to get verified USDA nutrition numbers.
Dietary goal does not need RAG because the LLM already understands it perfectly.

**File:** `app/agent/meal_agent.py`
```python
user_message = f"""
    My dietary goal : {dietary_goal}   ← plain text, no RAG
    My pantry items : {pantry_str}     ← each one will be searched in ChromaDB
"""
```

---

## 4. How do pantry items travel through the system?

Let's trace `"chicken breast"` through every single file.

```
STEP 1 — Browser  (frontend/index.html)
  User types: "chicken breast"
  JavaScript splits by comma → ["chicken breast"]
  Sends in JSON body: { pantry_items: ["chicken breast"] }

STEP 2 — Route  (app/routes/meal_routes.py)
  Pydantic validates pantry_items is a list of strings ✓
  Calls meal_controller.create_meal_plan(db, request)

STEP 3 — Controller  (app/controllers/meal_controller.py)
  Passes request.pantry_items to generate_meal_plan()

STEP 4 — Agent  (app/agent/meal_agent.py)
  pantry_str = ", ".join(pantry_items)
  → "chicken breast"
  Puts it in the user message sent to the LLM

STEP 5 — LLM reads the message and decides:
  "I need nutrition info for chicken breast.
   I will call search_food_nutrition."

STEP 6 — Nutrition Tool  (app/agent/tools/nutrition_tool.py)
  search_food_nutrition("chicken breast")
  Calls ChromaDB similarity search

STEP 7 — Vector Store  (app/rag/vector_store.py)
  "chicken breast" → converted to a vector by OpenAI Embeddings
  ChromaDB searches its 25 stored food documents
  Finds the closest match → returns the chicken breast document

STEP 8 — Tool returns to LLM:
  "Chicken Breast (100g): 165 calories, 31g protein,
   0g carbs, 3.6g fat. Lean protein source..."

STEP 9 — LLM uses this real data to build the meal plan
```

**Key point:** Pantry items are NEVER stored in ChromaDB.
They are always the search QUERY. ChromaDB only stores the 25 nutrition documents.

---

## 5. How does RAG work — what is stored vs what is searched?

RAG = Retrieval Augmented Generation.

**The problem RAG solves:**
If you ask the LLM "how many calories in chicken breast?", it might guess wrong.
LLMs hallucinate facts. We cannot trust made-up nutrition numbers.

**The RAG solution:**
Store real, verified nutrition data in ChromaDB.
When the user mentions a food, search ChromaDB first, then give the result to the LLM.
Now the LLM uses real data instead of guessing.

```
WHAT IS STORED IN CHROMADB (loaded once by scripts/seed_foods.py):
  25 food documents from data/sample_foods.json
  Each document looks like:
  "Chicken Breast (100g): 165 calories, 31g protein, 0g carbs, 3.6g fat.
   A lean, high-protein meat ideal for weight loss..."

  These are stored as VECTORS (lists of numbers) by OpenAI Embeddings.

WHAT IS USED AS A QUERY (on every request):
  The pantry item → "chicken breast"
  This is also converted to a vector
  ChromaDB finds the stored document with the most similar vector
  Returns the matching nutrition text
```

**Two phases of RAG:**

```
INDEXING (done once — scripts/seed_foods.py):
  data/sample_foods.json
       ↓
  Each food → LangChain Document
       ↓
  OpenAI converts text → vector numbers
       ↓
  Stored in ChromaDB on disk (./chroma_db/)

QUERYING (every request — app/agent/tools/nutrition_tool.py):
  "chicken breast"
       ↓
  OpenAI converts to vector
       ↓
  ChromaDB finds most similar stored vector
       ↓
  Returns the nutrition document text
       ↓
  Handed to the LLM as context
```

**Files involved:**
- `data/sample_foods.json` — the raw food data
- `scripts/seed_foods.py` — loads food data into ChromaDB (run once)
- `app/rag/food_loader.py` — reads JSON, creates Documents, adds to ChromaDB
- `app/rag/vector_store.py` — creates/loads the ChromaDB instance
- `app/agent/tools/nutrition_tool.py` — runs the search on every request

---

## 6. How does the RAG result get into the LLM's answer?

The RAG result does not go to the LLM directly.
It gets added as a **new message in the conversation**.
The LLM re-reads the full conversation — including tool results — before writing.

This is called the **message history** pattern.

```
Round 1 — Initial messages sent to LLM:
  Message 1 (system): "You are a nutritionist. Use these tools..."
  Message 2 (human):  "Create a plan. My pantry: chicken breast"
  → LLM responds: "I will call search_food_nutrition"

Round 2 — Tool result added as a new message:
  Message 1 (system): "You are a nutritionist..."
  Message 2 (human):  "Create a plan. My pantry: chicken breast"
  Message 3 (AI):     [called search_food_nutrition("chicken breast")]
  Message 4 (tool):   "Chicken Breast: 165 cal, 31g protein..."  ← ChromaDB result
  → LLM reads ALL 4 messages, then responds: "I will call calculate_daily_calories"

Round 3 — Calorie tool result added:
  Message 1 (system): "You are a nutritionist..."
  Message 2 (human):  "Create a plan. My pantry: chicken breast"
  Message 3 (AI):     [called search_food_nutrition]
  Message 4 (tool):   "Chicken Breast: 165 cal, 31g protein..."
  Message 5 (AI):     [called calculate_daily_calories]
  Message 6 (tool):   "Daily target: 1850 kcal"
  → LLM reads ALL 6 messages, then writes the final meal plan

Round 4 — Final answer:
  Message 7 (AI):     "Day 1 — Breakfast: Grilled chicken breast (165 cal, 31g protein)..."
```

**The key insight:**
Message 4 contains the ChromaDB result — "165 cal, 31g protein".
When the LLM writes Message 7 (the final plan), it can see Message 4 in its history.
That is how "165 cal" ends up in the meal plan. The LLM read it and used it.

```
RAG result → added as Tool Message → LLM reads conversation history → uses it in final answer
```

---

## 7. What does the agent tool loop look like?

The agent does not run all tools at once.
The LLM decides which tool to call next, runs it, reads the result, then decides again.
This repeats until the LLM has enough information to write the final answer.

```
User message arrives
       ↓
LLM reads message + sees available tools
       ↓
LLM decides: "Call calculate_daily_calories first"
       ↓
calorie_tool.py runs → returns "1850 kcal"
       ↓
Result added to message history
       ↓
LLM reads updated history
LLM decides: "Call search_food_nutrition for chicken breast"
       ↓
nutrition_tool.py → ChromaDB → returns "165 cal, 31g protein"
       ↓
Result added to message history
       ↓
LLM reads updated history
LLM decides: "Call generate_shopping_list"
       ↓
shopping_tool.py runs → returns "Shopping list: eggs, olive oil"
       ↓
Result added to message history
       ↓
LLM reads all results
LLM decides: "I have enough. Write the final answer."
       ↓
Final meal plan text returned
```

**The 3 tools and what they do:**

| Tool | File | What it does |
|---|---|---|
| `search_food_nutrition` | `nutrition_tool.py` | Queries ChromaDB for nutrition facts (RAG) |
| `calculate_daily_calories` | `calorie_tool.py` | Harris-Benedict formula — pure math |
| `generate_shopping_list` | `shopping_tool.py` | Compares pantry vs needed, returns missing items |

**File:** `app/agent/meal_agent.py` — this is where the agent and all tools are assembled.

---

## 8. Is the AI response saved to the database?

**Yes.** Every generated meal plan is saved to PostgreSQL immediately after the agent finishes.

This happens in `app/controllers/meal_controller.py`:

```python
# Agent generates the meal plan
meal_plan_text = generate_meal_plan(...)

# Controller saves it to PostgreSQL
meal_plan = MealPlan(
    user_id        = request.user_id,
    dietary_goal   = request.dietary_goal,
    pantry_items   = request.pantry_items,   # what the user had
    meal_plan_text = meal_plan_text,          # full AI response saved here
)
db.add(meal_plan)
db.commit()   # writes to PostgreSQL permanently
```

**What gets saved in the `meal_plans` table:**

```
id             → auto-generated number (1, 2, 3...)
user_id        → which user this belongs to
dietary_goal   → "weight_loss" / "muscle_gain" / "maintenance"
pantry_items   → ["chicken breast", "rice"] — the original input
meal_plan_text → the complete AI-generated 7-day meal plan
created_at     → timestamp
```

**This is why the History tab works.**
When you open History and enter your User ID, it calls `GET /meal-plans/user/{id}`
which reads all saved rows from the `meal_plans` table for that user.

```
History tab → GET /meal-plans/user/1
                    ↓
             meal_routes.py
                    ↓
             meal_controller.get_user_meal_plans(db, user_id)
                    ↓
             SELECT * FROM meal_plans WHERE user_id = 1
                    ↓
             Returns list of past meal plans → displayed on screen
```

---

## Quick reference — the files and their single job

```
frontend/index.html          → what the user sees and clicks
app/main.py                  → starts FastAPI, registers routes, adds CORS
app/config.py                → reads .env file (API keys, DB URL)
app/database.py              → connects to PostgreSQL, gives sessions to routes

app/routes/meal_routes.py    → receives HTTP request, validates with Pydantic
app/controllers/meal_controller.py  → calls agent, saves result to DB
app/agent/meal_agent.py      → creates LLM + tools, runs the agent loop
app/agent/tools/nutrition_tool.py   → searches ChromaDB (RAG)
app/agent/tools/calorie_tool.py     → calculates daily calories (math)
app/agent/tools/shopping_tool.py    → compares pantry vs needed items

app/rag/vector_store.py      → creates/loads ChromaDB instance from disk
app/rag/food_loader.py       → loads sample_foods.json into ChromaDB
data/sample_foods.json       → 25 USDA-style foods with nutrition facts
scripts/seed_foods.py        → run once to populate ChromaDB

app/models/user.py           → users table definition
app/models/meal_plan.py      → meal_plans table definition
app/schemas/user_schema.py   → shape of User data in/out of API
app/schemas/meal_schema.py   → shape of MealPlan data in/out of API
```
