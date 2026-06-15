"""
Run this script ONCE to load food data into ChromaDB.

  python scripts/seed_foods.py

It reads data/sample_foods.json, converts each food into a vector embedding,
and stores everything in ./chroma_db (created automatically).

After seeding, the AI agent can search the food database using plain English
(e.g. "high protein low calorie food" will find chicken breast and tuna).
"""

import sys
import os

# Allow imports from the project root (e.g. "from app.rag...")
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.rag.food_loader import load_foods_into_chromadb

if __name__ == "__main__":
    print("Seeding ChromaDB with USDA food nutrition data...")
    load_foods_into_chromadb()
    print("Done! You can now start the API server.")
