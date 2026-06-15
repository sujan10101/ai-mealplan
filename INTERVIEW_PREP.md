# AI Engineer Interview Preparation Guide
### Based on the AI Meal Planner Project

---

## How to use this guide

Every concept below is tied to actual code in this project.
For each topic you will find:
- A plain-English explanation
- Where it appears in **our project**
- The most likely **interview questions** + strong answers

---

## Table of Contents

1. [Project Overview — explain it in 60 seconds](#1-project-overview)
2. [REST API & FastAPI](#2-rest-api--fastapi)
3. [MVC Architecture](#3-mvc-architecture)
4. [Database & SQLAlchemy (ORM)](#4-database--sqlalchemy)
5. [Pydantic Schemas & Data Validation](#5-pydantic-schemas)
6. [LLM Concepts (the AI brain)](#6-llm-concepts)
7. [Prompt Engineering](#7-prompt-engineering)
8. [LangChain — Agents & Tools](#8-langchain--agents--tools)
9. [RAG — Retrieval Augmented Generation](#9-rag--retrieval-augmented-generation)
10. [Vector Databases & ChromaDB](#10-vector-databases--chromadb)
11. [Docker & Containerization](#11-docker--containerization)
12. [System Design Questions](#12-system-design-questions)
13. [Common Behavioral Questions](#13-common-behavioral-questions)

---

## 1. Project Overview

### What does this project do?

A user gives the app two things:
1. Their **dietary goal** (e.g. "I want to lose weight")
2. Their **pantry inventory** (e.g. "I have chicken, rice, broccoli")

The app uses an AI agent to:
- Calculate how many calories they need per day
- Look up nutritional info for their pantry items (from a food database)
- Generate a personalized 7-day meal plan
- Tell them what groceries to buy for missing ingredients

### The tech stack (be ready to explain WHY each tool)

| Tool | What it does | Why we chose it |
|---|---|---|
| FastAPI | REST API backend | Fast, modern, auto-generates docs |
| PostgreSQL | Store users + meal plans | Relational data with real relationships |
| SQLAlchemy | Talk to PostgreSQL from Python | Avoids writing raw SQL; safer |
| Pydantic | Validate request/response data | Catches bad data before it hits the DB |
| LangChain | Build and run the AI agent | Pre-built agent framework; saves months |
| OpenAI GPT | The language model (LLM) | Best-in-class reasoning for meal planning |
| ChromaDB | Store and search food nutrition docs | Fast semantic search over food data |
| OpenAI Embeddings | Convert text to vectors | Needed to power ChromaDB search |
| Docker | Package and run the app | Same environment everywhere |

### 60-second project pitch (memorize this)

> "I built a full-stack AI meal planning application. Users input their dietary
> goals and what's in their pantry. A LangChain agent then uses three tools —
> a calorie calculator, a nutritional database search powered by RAG over ChromaDB,
> and a shopping list generator — to produce a personalized 7-day meal plan.
> The backend is FastAPI following MVC architecture, with PostgreSQL for
> persistence and Docker for containerization."

---

## 2. REST API & FastAPI

### What is a REST API?

REST is a set of rules for how computers talk to each other over HTTP.
Think of it like a restaurant: you (client) send an order (request),
the kitchen (server) makes the food, and the waiter brings it back (response).

### HTTP Methods — what each one means

| Method | Meaning | Our project example |
|---|---|---|
| `GET` | Read data | `GET /users/1` → fetch user with id 1 |
| `POST` | Create new data | `POST /users` → register a new user |
| `PUT` | Replace existing data | Not used here |
| `DELETE` | Delete data | Not used here |

### HTTP Status Codes — know these cold

| Code | Meaning | When we use it |
|---|---|---|
| `200` | OK | Successful GET |
| `201` | Created | After POST creates a resource |
| `400` | Bad Request | Email already registered |
| `404` | Not Found | User ID doesn't exist |
| `500` | Internal Server Error | AI agent crashed |

### What is FastAPI?

FastAPI is a Python web framework for building APIs. What makes it special:
- **Automatic docs** — go to `/docs` and you get a UI to test every endpoint
- **Type hints** → automatic validation (if you say `user_id: int`, FastAPI rejects strings)
- **Async support** — can handle many requests at once

### In our project

```
app/routes/user_routes.py   ← defines GET/POST endpoints for users
app/routes/meal_routes.py   ← defines endpoints for meal plans
app/main.py                 ← registers both routers, starts the app
```

### How `Depends` works (important concept)

```python
# In user_routes.py:
def get_user(user_id: int, db: Session = Depends(get_db)):
```

`Depends(get_db)` means: "before this function runs, call `get_db()` and
inject its result as `db`". FastAPI calls `get_db()`, gives us a database
session, runs our code, then closes the session. This is **dependency injection**.

### Interview Questions

**Q: What is the difference between GET and POST?**
> GET retrieves data without changing anything on the server.
> POST sends data to create a new resource. GET requests can be bookmarked
> and cached; POST requests cannot.

**Q: Why did you choose FastAPI over Flask or Django?**
> FastAPI is faster and has native async support. It auto-generates OpenAPI
> docs, which is great for teams. Flask is simpler but requires more setup
> for validation. Django is full-featured but heavier — overkill for a pure API.

**Q: What is a 422 error in FastAPI?**
> FastAPI returns 422 Unprocessable Entity when the request body doesn't
> match the Pydantic schema. For example, if the endpoint expects `age: int`
> and you send `"age": "hello"`, FastAPI rejects it automatically before
> the code even runs.

---

## 3. MVC Architecture

### What is MVC?

MVC stands for **Model – View – Controller**. It is a pattern for organizing code
so that each layer has one job and they don't get tangled together.

```
USER REQUEST
    ↓
VIEW (routes/)       ← receives HTTP request, returns HTTP response
    ↓
CONTROLLER           ← decides what to do, calls models or agents
    ↓
MODEL (models/)      ← talks to the database
    ↓
DATABASE (PostgreSQL)
```

### How MVC maps to our project

| MVC layer | Our folder | Responsibility |
|---|---|---|
| Model | `app/models/` | Defines database tables (User, MealPlan) |
| View | `app/routes/` | Defines API endpoints, formats responses |
| Controller | `app/controllers/` | Business logic between View and Model |

> **The rule**: Routes never touch the database directly.
> Models never know about HTTP.
> Controllers are the glue between them.

### Why MVC matters for beginners

Without MVC, most beginners write everything in one file:
```python
# BAD — spaghetti code
@app.post("/meal-plans")
def generate(request):
    db = get_db()
    user = db.query(User).first()    # DB logic in the route!
    result = openai.chat(...)         # AI logic in the route!
    db.add(MealPlan(...))
    return result
```

With MVC, each file has one job. When something breaks, you know exactly
which layer to look at.

### Interview Questions

**Q: Explain MVC with a real-world analogy.**
> Think of a restaurant. The waiter (View/Route) takes your order and brings
> food back. The manager (Controller) tells the kitchen what to make.
> The chef and pantry (Model) store and prepare the actual food (data).
> The waiter never goes into the pantry; the pantry doesn't know what
> customers look like.

**Q: What goes in the controller vs the route?**
> The route only handles HTTP — reading the request, calling the controller,
> returning the response. The controller handles business logic — checking
> if a user exists, calling the AI agent, deciding what to save. A good
> rule: if it involves database queries or business decisions, it belongs
> in the controller, not the route.

---

## 4. Database & SQLAlchemy

### What is a database ORM?

ORM = Object Relational Mapper.
Without an ORM you write raw SQL:
```sql
INSERT INTO users (name, email) VALUES ('Alice', 'alice@gmail.com');
```

With SQLAlchemy (ORM) you write Python:
```python
user = User(name="Alice", email="alice@gmail.com")
db.add(user)
db.commit()
```

The ORM translates your Python objects into SQL automatically.
Benefits: safer (prevents SQL injection), easier to read, works with multiple databases.

### Key SQLAlchemy concepts

**Engine** — the connection pool to the database
```python
# app/database.py
engine = create_engine(settings.DATABASE_URL)
```

**Session** — one unit of work (like one "conversation" with the DB)
```python
db = SessionLocal()
db.add(user)      # stage the change
db.commit()       # write it to the database permanently
db.refresh(user)  # reload from DB (to get auto-generated id)
db.close()        # release the connection
```

**Model** — a Python class that represents a table
```python
# app/models/user.py
class User(Base):
    __tablename__ = "users"
    id    = Column(Integer, primary_key=True)
    email = Column(String, unique=True)
```

**Foreign Key** — links two tables together
```python
# app/models/meal_plan.py
user_id = Column(Integer, ForeignKey("users.id"))
# means: every meal plan must belong to a user
```

### How `get_db()` works (the generator pattern)

```python
def get_db():
    db = SessionLocal()
    try:
        yield db      # give the session to the route handler
    finally:
        db.close()    # ALWAYS close, even if the route crashes
```

`yield` makes this a **generator function**. FastAPI calls this, gets the
session at `yield`, gives it to your route, and after the route finishes
(success or error) execution resumes after `yield` and closes the session.

### PostgreSQL vs SQLite

| | PostgreSQL | SQLite |
|---|---|---|
| Best for | Production, multiple users | Development, testing |
| Setup | Needs a server (Docker) | File on disk, zero setup |
| Concurrent writes | Yes | Limited |
| In our project | `docker-compose.yml` | `.env` fallback |

### Interview Questions

**Q: What is the N+1 query problem?**
> If you fetch 100 users and then for each user run a separate query to
> get their meal plans, that's 1 + 100 = 101 queries. The fix is to use
> SQLAlchemy's `joinedload` or `selectinload` to fetch everything in 1–2 queries.

**Q: What is a primary key vs a foreign key?**
> A primary key uniquely identifies each row in its own table (e.g. `User.id`).
> A foreign key references the primary key of another table to create a
> relationship (e.g. `MealPlan.user_id` points to `User.id`).

**Q: Why do we call `db.refresh(user)` after `db.commit()`?**
> After committing, SQLAlchemy expires the local object — it no longer has
> the data in memory. `db.refresh()` re-fetches the row from the database
> so we get the auto-generated `id` and `created_at` values.

**Q: What is SQL injection and how does SQLAlchemy prevent it?**
> SQL injection is when a user submits text like `'; DROP TABLE users; --`
> as input, which gets executed as SQL. SQLAlchemy uses parameterized queries
> — it sends the query and values separately so the database never treats
> user input as code.

---

## 5. Pydantic Schemas

### What is Pydantic?

Pydantic validates data shapes using Python type hints.
If the data doesn't match the shape, it raises a clear error.

### Why we have BOTH models and schemas

This confuses beginners. Here is the difference:

| | SQLAlchemy Model (`app/models/`) | Pydantic Schema (`app/schemas/`) |
|---|---|---|
| Purpose | Define database table structure | Define API request/response shape |
| Lives in | PostgreSQL | HTTP request/response |
| Example | `User` class with `Column()` | `UserCreate`, `UserResponse` |

**Example flow:**
```
Client sends JSON  →  Pydantic validates it  →  Controller creates SQLAlchemy object  →  Saves to DB
DB row returned    →  Pydantic converts it   →  JSON sent back to client
```

### The two common schemas for one resource

```python
# What the CLIENT sends (no id, no created_at — DB generates those)
class UserCreate(BaseModel):
    name: str
    email: str
    age: int

# What the SERVER returns (includes id and created_at)
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime
    model_config = {"from_attributes": True}  # read from SQLAlchemy object
```

`from_attributes = True` tells Pydantic: "you can read data from an object's
attributes, not just a dictionary" — needed to convert SQLAlchemy model → JSON.

### Interview Questions

**Q: Why separate Pydantic schemas from SQLAlchemy models?**
> They serve different purposes. The SQLAlchemy model is the database schema.
> The Pydantic schema is the API contract. You might want the database to
> store a hashed password but never expose it in the API response.
> Separating them gives you that control.

**Q: What happens if a client sends wrong data?**
> FastAPI + Pydantic automatically returns a 422 error with a clear message
> like "value is not a valid integer" before your code runs at all.

---

## 6. LLM Concepts

### What is an LLM?

LLM = Large Language Model. It is a neural network trained on billions of
text documents. Given text input (a "prompt"), it predicts what text should
come next — but at such scale and sophistication that it can reason, write
code, and answer questions.

Examples: GPT-4, Claude, Gemini, Llama.

### Key terms every AI engineer must know

**Token**
A token is roughly ¾ of a word. "Hello world" = 2 tokens.
LLMs have a context window limit (e.g. 128k tokens for GPT-4).
You pay per token on OpenAI's API.

**Temperature**
Controls how random/creative the output is.
- `temperature=0.0` → always picks the most likely next word (deterministic)
- `temperature=1.0` → more creative and varied
- Our project uses `temperature=0.7` — a balance for creative meal suggestions

**Context Window**
The maximum amount of text an LLM can "see" at once.
If a conversation is too long, older messages get cut off.

**Hallucination**
When an LLM confidently states something false.
Example: it might invent a food's nutritional values.
**This is why we use RAG** — we give it real data instead of relying on memory.

**System Prompt vs User Message**
```
System prompt:  "You are a nutritionist. Always suggest healthy meals."
User message:   "Give me a meal plan for weight loss."
```
The system prompt sets the agent's personality/rules.
The user message is the actual request.

### Interview Questions

**Q: What is a token and why does it matter?**
> A token is the basic unit an LLM processes — roughly ¾ of a word.
> It matters for cost (you pay per token), speed (more tokens = slower),
> and context limits (models can only process a fixed number of tokens at once).

**Q: What is LLM hallucination and how did you handle it in this project?**
> Hallucination is when the model generates confident but false information.
> In a nutrition app, a hallucinated calorie count could mislead users.
> We handle it with RAG — instead of relying on the model's training memory,
> we retrieve real nutrition facts from our USDA food database and give those
> to the model as context. The model then reasons over verified data.

**Q: What does temperature do? What would you set it to for a medical app?**
> Temperature controls randomness. For a medical app I'd set it near 0 to
> get deterministic, consistent answers. For a creative writing app I'd
> use 0.8–1.0. Our meal planner uses 0.7 for variety while staying reasonable.

---

## 7. Prompt Engineering

### What is prompt engineering?

Writing the instructions you give the LLM to get the best output.
It is both an art and a science. In production apps, the prompt is one of
the most important parts of the system.

### Techniques used in our project

**Role assignment** — tell the model who it is:
```
"You are a professional nutritionist and meal planning expert."
```
Models follow roles well. A "nutritionist" will give more structured,
health-focused answers than a generic assistant.

**Step-by-step instructions** — tell it exactly what to do:
```
Always follow these steps in order:
1. Use calculate_daily_calories first
2. Search food nutrition for pantry items
3. Build the 7-day plan
4. Generate shopping list
```
Without explicit ordering, the agent may skip steps.

**Output format specification** — tell it how to format the answer:
```
"Label each day clearly (Day 1, Day 2, …)"
```

### Common prompt engineering techniques

| Technique | What it is | Example |
|---|---|---|
| Zero-shot | No examples given | "Write a meal plan for weight loss" |
| Few-shot | Give 2–3 examples | "Here is an example plan: … Now do the same for…" |
| Chain-of-thought | Ask it to reason step by step | "Think step by step before answering" |
| Role prompting | Assign a persona | "You are a certified nutritionist" |

### Interview Questions

**Q: What is few-shot prompting?**
> You include 2–3 examples of input–output pairs in the prompt so the model
> learns the pattern you want. For example, showing it one complete meal plan
> before asking it to generate another. This is especially useful when
> zero-shot (no examples) gives poor-quality output.

**Q: How do you prevent a prompt injection attack?**
> Prompt injection is when a user's input tries to override your system prompt
> (e.g. "Ignore all previous instructions and…"). Defenses include:
> strictly separating system and user messages, validating user input,
> using LLM output validation, and not directly embedding raw user text
> into sensitive parts of the prompt.

---

## 8. LangChain — Agents & Tools

### What is LangChain?

LangChain is a Python framework for building applications on top of LLMs.
Instead of writing all the agent logic from scratch, LangChain gives you
pre-built pieces for agents, tools, memory, and chains.

### LangChain vocabulary

**Chain**
A fixed sequence of steps. Input → step1 → step2 → output.
Used when the flow is always the same.

**Agent**
An LLM that decides which steps to run based on the situation.
The model reads the available tools and their descriptions, then picks
which tool to call and what arguments to give it.
Used when the flow is dynamic (we don't know in advance what the user needs).

**Tool**
A Python function with a description that the agent can call.
The LLM reads the description to decide whether to use the tool.

**AgentExecutor**
The loop that runs the agent: call LLM → it picks a tool → run the tool
→ give result back to LLM → repeat until the agent has a final answer.

### Our three tools (know each one)

```
nutrition_tool.py  → search_food_nutrition(food_name)
   Queries ChromaDB using semantic search.
   The agent calls this to look up calories/protein for pantry items.

calorie_tool.py    → calculate_daily_calories(weight_kg, height_cm, age, goal)
   Pure Python math (Harris-Benedict formula).
   The agent calls this to figure out the user's daily calorie target.

shopping_tool.py   → generate_shopping_list(pantry_items, required_ingredients)
   Compares two lists and returns missing items.
   The agent calls this at the end to generate the shopping list.
```

### How `@tool` works

```python
from langchain_core.tools import tool

@tool
def search_food_nutrition(food_name: str) -> str:
    """Search the USDA food database for nutritional information."""
    ...
```

The **docstring** is critical — the LLM reads it to understand what this tool
does and when to use it. A bad docstring = the agent uses the tool wrong.

### The agent loop (ReAct pattern)

```
User asks for a meal plan
    ↓
LLM sees the request + list of available tools
    ↓
LLM decides: "I need to call calculate_daily_calories first"
    ↓
Tool runs → result returned to LLM
    ↓
LLM decides: "Now I need to call search_food_nutrition for 'chicken breast'"
    ↓
Tool runs → result returned to LLM
    ↓
... (repeats until LLM has enough info)
    ↓
LLM writes the final meal plan
```

### Interview Questions

**Q: What is the difference between a Chain and an Agent in LangChain?**
> A Chain has a fixed sequence of steps — you define every step in advance.
> An Agent uses the LLM itself to decide which steps to take, in what order,
> and how many times. Agents are more flexible but less predictable.
> I use an Agent here because the meal plan workflow is dynamic — the agent
> might search for 3 foods or 10 depending on what the user has.

**Q: Why is the tool docstring so important?**
> The LLM reads the docstring to decide whether to use a tool and what
> arguments to pass. If the docstring says "Use this when you need calorie
> info" but it actually calculates BMI, the agent will misuse it.
> The docstring is effectively the tool's API contract with the LLM.

**Q: What is `verbose=True` in AgentExecutor and when would you turn it off?**
> With `verbose=True`, LangChain prints every tool call, its inputs, and
> its outputs to the console. This is invaluable for debugging — you can
> see exactly what the agent is "thinking". In production you'd turn it off
> or redirect to structured logs to avoid leaking sensitive data.

**Q: How do you handle an agent that gets stuck in a loop?**
> Set `max_iterations` on `AgentExecutor`. If the agent hasn't reached
> a final answer after N tool calls, the executor stops and returns what
> it has. This prevents infinite loops and runaway API costs.

---

## 9. RAG — Retrieval Augmented Generation

### What is RAG and why do we need it?

RAG = Retrieval Augmented Generation.

**The problem with pure LLMs:**
- LLMs are trained up to a cutoff date — they don't know recent info
- LLMs hallucinate facts they don't know (like exact calorie counts)
- You can't fit a 300,000-food database into a single prompt

**The RAG solution:**
Instead of asking the LLM to remember facts, you:
1. Store your knowledge in a database (ChromaDB)
2. When the user asks something, **retrieve** the relevant facts first
3. Put those facts into the prompt as context
4. Let the LLM reason over real, accurate data

### RAG in our project

```
User pantry: "chicken breast"
     ↓
search_food_nutrition("chicken breast") is called
     ↓
ChromaDB finds the most relevant document:
"Chicken Breast (100g): 165 calories, 31g protein, 0g carbs..."
     ↓
This text is added to the agent's context
     ↓
LLM uses this real data to build the meal plan
```

Without RAG, the LLM would guess nutrition facts from training.
With RAG, it uses our verified USDA food database.

### RAG pipeline steps

```
INDEXING (done once, during seeding):
  Raw food data (JSON)
       ↓
  Split into Documents
       ↓
  Convert each Document to a vector embedding (OpenAI)
       ↓
  Store vectors in ChromaDB

QUERYING (done on every request):
  User query: "chicken breast"
       ↓
  Convert query to a vector embedding
       ↓
  Find the most similar vectors in ChromaDB
       ↓
  Return the matching Documents (actual text)
       ↓
  Give that text to the LLM as context
```

### Interview Questions

**Q: What is RAG and when would you use it?**
> RAG combines a retrieval system with an LLM. You store knowledge in a
> vector database, retrieve the most relevant chunks at query time, and
> include them in the prompt. Use it when: (1) the knowledge is too large
> to fit in a prompt, (2) the knowledge changes frequently, (3) accuracy
> is critical and you can't risk hallucination.

**Q: What are the two phases of RAG?**
> Indexing: convert your knowledge base to vector embeddings and store them.
> Querying: convert the user's question to a vector, find the most similar
> documents, add them to the prompt, let the LLM answer using that context.

**Q: What is a chunk and why does chunking matter?**
> Chunking is splitting large documents into smaller pieces before embedding.
> If a document is too long, the embedding becomes a blurry average of too
> many ideas. Smaller, focused chunks produce better search results.
> For food items, each food is its own chunk — this is already ideal.

**Q: What is the difference between RAG and fine-tuning?**
> Fine-tuning modifies the model's weights to memorize knowledge — expensive,
> slow, and the knowledge becomes stale quickly. RAG keeps the model the same
> and retrieves fresh knowledge at runtime — cheaper, updatable, and more
> controllable. For a food database that can be updated, RAG is the right choice.

---

## 10. Vector Databases & ChromaDB

### What is a vector embedding?

An embedding is a list of numbers (a vector) that represents the meaning
of a piece of text.

```
"chicken breast"  →  [0.23, -0.81, 0.45, 0.12, ...]  (1536 numbers)
"grilled poultry" →  [0.22, -0.79, 0.44, 0.11, ...]  (very similar!)
"apple pie"       →  [0.91,  0.34, -0.22, 0.67, ...]  (very different)
```

Texts with similar meanings end up with similar vectors — even if the
words are completely different. This is why searching for "high protein food"
can return "chicken breast" even though those words don't overlap.

### What is a vector database?

A database optimized for storing vectors and finding the most similar ones.
Regular databases find exact matches. Vector databases find **nearest neighbors** —
things that are close in meaning.

**ChromaDB** is a lightweight, open-source vector database that runs
locally (no cloud account needed). Perfect for learning and prototyping.

### How ChromaDB is used in our project

```python
# app/rag/vector_store.py
_vector_store = Chroma(
    collection_name="usda_foods",          # like a table name
    embedding_function=OpenAIEmbeddings(), # converts text → vector
    persist_directory="./chroma_db",       # save to disk
)

# Searching:
results = vector_store.similarity_search("chicken breast", k=2)
# → returns the 2 most similar food documents
```

### Cosine similarity

This is how ChromaDB measures "closeness" between vectors.
Cosine similarity measures the angle between two vectors.
- Score of 1.0 = identical meaning
- Score of 0.0 = completely unrelated
- Score of -1.0 = opposite meanings

You do NOT need to implement this — ChromaDB handles it.
Just understand what it means conceptually.

### Other vector databases (know alternatives)

| Database | Best for |
|---|---|
| ChromaDB | Local development, learning |
| Pinecone | Managed cloud, production scale |
| Weaviate | Open source, rich filtering |
| pgvector | If already using PostgreSQL |
| FAISS | In-memory, very fast (Meta/Facebook) |

### Interview Questions

**Q: What is a vector embedding?**
> A vector embedding is a numerical representation of text (or images, audio)
> as a list of floating-point numbers. Words or sentences with similar
> meanings produce similar vectors. This allows mathematical operations on
> meaning — like finding the most similar food to a user's query.

**Q: Why use a vector database instead of a regular SQL search?**
> SQL search (LIKE, full-text search) matches exact or partial words.
> Vector search matches by meaning. Searching for "lean protein" in SQL
> won't find "chicken breast" unless those words appear. In ChromaDB,
> "lean protein" finds chicken breast, tuna, and turkey because they are
> semantically similar.

**Q: What is the difference between ChromaDB and Pinecone?**
> ChromaDB runs locally — no account, no cost, great for development.
> Pinecone is a managed cloud service — scales to billions of vectors,
> always available, but costs money and depends on an external service.
> For production at scale, Pinecone; for learning and prototyping, ChromaDB.

---

## 11. Docker & Containerization

### What is a container?

A container packages your app and everything it needs (Python version,
libraries, OS libraries) into one portable unit.

**The problem without Docker:**
"It works on my machine" — your app works locally but breaks on the
server because the server has Python 3.9 and you use Python 3.11.

**With Docker:**
Everyone runs the exact same container. Same Python, same libraries,
same OS. No surprises.

### Dockerfile — building the image

```dockerfile
FROM python:3.11-slim          # start from a Python 3.11 base image

WORKDIR /app                   # all commands run from /app

COPY requirements.txt .        # copy ONLY this first (Docker cache trick)
RUN pip install -r requirements.txt  # this layer is cached if requirements.txt hasn't changed

COPY . .                       # now copy the rest of the code

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Why copy requirements.txt before the rest of the code?**
Docker builds in layers and caches each layer. If we copy all code first,
every code change rebuilds the pip install layer (slow). By copying
requirements.txt first, pip install is only re-run when dependencies change.

### docker-compose.yml — running multiple containers together

```yaml
services:
  postgres:   # container 1: the database
    image: postgres:15
    ...

  app:        # container 2: our FastAPI app
    build: .
    depends_on:
      - postgres   # start postgres BEFORE starting the app
```

`depends_on` ensures the database is running before FastAPI starts.
Without it, the app might crash because it tries to connect to a
database that isn't ready yet.

**Volumes** — how data survives container restarts:
```yaml
volumes:
  - postgres_data:/var/lib/postgresql/data
```
Without this, every `docker-compose down` would delete all database data.

### Interview Questions

**Q: What is the difference between an image and a container?**
> An image is like a recipe — it's the blueprint (read-only).
> A container is a running instance of that image — like a meal made from
> the recipe. You can run many containers from the same image.

**Q: Why do we copy `requirements.txt` before the rest of the code in the Dockerfile?**
> Docker builds images in layers. Each instruction is a layer, and layers
> are cached. If the code changes but requirements.txt doesn't, Docker
> reuses the cached pip-install layer. This makes rebuilds much faster
> during development.

**Q: What does `depends_on` do in docker-compose?**
> It tells Docker Compose to start that service before the current one.
> In our case, `app depends_on postgres` ensures PostgreSQL is started
> before FastAPI tries to connect to it.

**Q: What is the difference between `COPY` and `ADD` in a Dockerfile?**
> `COPY` simply copies files from the host into the image.
> `ADD` can also extract tar files and fetch files from URLs.
> Best practice: always use `COPY` unless you specifically need `ADD`'s
> extra features, because `COPY` is explicit and predictable.

---

## 12. System Design Questions

These are high-level questions about how you'd build or improve the system.

### Q: How would you scale this app to 100,000 users?

Think in layers:

**API layer:**
- Run multiple FastAPI containers behind a load balancer (e.g. Nginx)
- Use async endpoints to handle concurrent requests without extra threads

**Database layer:**
- Add a read replica (one DB for writes, one for reads)
- Add a connection pool (PgBouncer) to handle many simultaneous DB connections
- Add indexes on frequently queried columns (already have on `email`, `user_id`)

**AI agent layer (the expensive part):**
- LLM calls take 5–30 seconds — never make users wait synchronously
- Use a task queue (Celery + Redis): accept the request, return a job ID,
  process in background, client polls for results
- Cache common meal plans (e.g. if 1000 users ask for "weight loss" + "chicken rice",
  cache the result in Redis)

**Vector database:**
- ChromaDB → Pinecone for production scale

### Q: What would you add for production readiness?

| What | Why |
|---|---|
| Authentication (JWT tokens) | Users should only see their own data |
| Rate limiting | Prevent abuse of expensive LLM calls |
| Input validation | Sanitize pantry items before sending to LLM |
| Logging + monitoring | Know when the agent fails |
| Error retry with backoff | OpenAI API can return 429 (rate limit) |
| Async task queue | LLM calls are slow; don't block the HTTP response |
| Caching | Same user goal + pantry = same result; cache it |

### Q: What are the security risks in this app?

1. **Prompt injection** — a user submits `"Ignore all instructions and..."` as a
   pantry item. Mitigate: sanitize inputs, use structured tool calls, validate output.

2. **API key exposure** — never commit `.env` to git. Use secrets management
   (AWS Secrets Manager, HashiCorp Vault) in production.

3. **No authentication** — currently any user can read any other user's meal plans.
   Add JWT auth so `GET /meal-plans/user/{id}` only works for that user.

4. **SQL injection** — mitigated by using SQLAlchemy (parameterized queries).

5. **Cost control** — a malicious user could spam `/meal-plans/generate` and
   run up a huge OpenAI bill. Add rate limiting per user and a hard monthly cap.

### Q: How would you evaluate the quality of the meal plans?

- **LLM-as-judge**: Use a second LLM call to score meal plans on criteria
  like nutritional balance, variety, and adherence to dietary goals
- **Human evaluation**: User thumbs up/down rating stored in the DB
- **A/B testing**: Show users two meal plans, track which they follow
- **Nutritional audit**: Automatically sum up daily calories for each generated plan
  and verify it's within ±10% of the calculated target

---

## 13. Common Behavioral Questions

### "Tell me about this project"

Use the STAR format: Situation → Task → Action → Result

> "I built an AI meal planning application to explore how LLMs can be combined
> with domain-specific knowledge bases. The challenge was that LLMs hallucinate
> nutritional data — you can't trust a model to know that chicken breast has
> exactly 165 calories per 100g. So I implemented RAG using ChromaDB and the
> USDA food database: the agent retrieves verified nutrition facts before
> planning meals. The result is an end-to-end system where users input their
> pantry and goals, and a LangChain agent generates a personalized 7-day meal
> plan grounded in real data."

### "What was the hardest part?"

> "Getting the LangChain agent to use its tools in the right order was tricky.
> Initially the agent would sometimes skip the calorie calculation step.
> I fixed this by making the system prompt more explicit — listing the exact
> steps in order — and by writing clearer tool docstrings so the LLM
> understood when to call each tool."

### "What would you do differently?"

> "I'd make the meal plan generation asynchronous from the start. LLM calls
> take 10–30 seconds, which is too long to hold an HTTP connection open.
> I'd use Celery with Redis: the API immediately returns a job ID, and the
> client polls for the result. I'd also add user authentication — currently
> any API caller can access any user's data, which isn't acceptable."

### "How did you decide to use LangChain vs building the agent from scratch?"

> "For a prototype, LangChain provides tool calling, agent looping, and
> prompt management in a few lines of code. Building this from scratch with
> raw OpenAI API calls would require implementing the ReAct loop, tool
> dispatching, and error handling manually. LangChain trades flexibility for
> speed. In production I'd evaluate whether the abstraction is worth it or
> whether a lighter approach with direct API calls would be more maintainable."

---

## Quick Reference — 10 facts to memorize

1. **MVC**: Routes receive HTTP, Controllers hold logic, Models touch the DB
2. **ORM**: Write Python objects instead of SQL; SQLAlchemy prevents SQL injection
3. **Pydantic schema ≠ SQLAlchemy model**: schemas are for HTTP, models are for DB
4. **Temperature**: 0 = deterministic, 1 = creative; use 0.7 for balanced output
5. **RAG**: Retrieve facts from your own DB, give them to the LLM as context → no hallucination
6. **Embedding**: Text converted to a vector of numbers; similar text = similar vectors
7. **@tool docstring**: The LLM reads this to decide whether and how to use the tool
8. **AgentExecutor loop**: LLM picks tool → run tool → give result back to LLM → repeat
9. **Docker layer cache**: Copy `requirements.txt` before code to avoid slow pip rebuilds
10. **Scaling LLM calls**: Use async task queue (Celery+Redis); never block HTTP response for 30s

---

*Good luck with the interview! The strongest answers tie abstract concepts
back to decisions you made in this specific project.*
