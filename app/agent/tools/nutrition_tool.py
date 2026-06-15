from langchain_core.tools import tool
from app.rag.vector_store import get_vector_store


@tool
def search_food_nutrition(food_name: str) -> str:
    """
    Search the USDA food database for nutritional information about a food.

    Use this tool when you need to know the calories, protein, carbs, or fat
    of an ingredient (e.g. 'chicken breast', 'brown rice', 'avocado').
    """
    vector_store = get_vector_store()

    # similarity_search finds the most relevant food documents for our query
    results = vector_store.similarity_search(food_name, k=2)

    if not results:
        return f"No nutrition data found for '{food_name}'."

    # Return the plain-English nutrition descriptions
    return "\n\n".join(doc.page_content for doc in results)
