import json
from pathlib import Path
from langchain_core.documents import Document
from app.rag.vector_store import get_vector_store


def load_foods_into_chromadb() -> None:
    """
    Read food data from data/sample_foods.json and store it in ChromaDB.

    Each food becomes a Document whose page_content is a plain-English
    description of its nutrition facts — that's what gets turned into a
    vector embedding so the AI can search it by meaning.

    Run once via:  python scripts/seed_foods.py
    """
    foods_file = Path("data/sample_foods.json")

    with open(foods_file) as f:
        foods = json.load(f)

    # Convert each food dict into a LangChain Document
    documents = [
        Document(
            page_content=food["description"],   # embedded as a vector
            metadata={                           # stored as plain fields
                "name": food["name"],
                "calories": food["calories"],
                "protein_g": food["protein_g"],
                "carbs_g": food["carbs_g"],
                "fat_g": food["fat_g"],
            },
        )
        for food in foods
    ]

    vector_store = get_vector_store()
    vector_store.add_documents(documents)

    print(f"✓ Loaded {len(documents)} foods into ChromaDB")
