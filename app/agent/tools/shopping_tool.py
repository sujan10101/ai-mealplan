from langchain_core.tools import tool


@tool
def generate_shopping_list(pantry_items: str, required_ingredients: str) -> str:
    """
    Compare the user's pantry against the ingredients needed for the meal plan
    and return only the items they still need to buy.

    Args:
        pantry_items:         comma-separated list of what the user already has
                              e.g. "chicken breast, rice, broccoli"
        required_ingredients: comma-separated list of what the meal plan needs
                              e.g. "chicken breast, salmon, rice, spinach, eggs"
    """
    pantry = {item.strip().lower() for item in pantry_items.split(",")}
    required = [item.strip().lower() for item in required_ingredients.split(",")]

    missing = [item for item in required if item not in pantry]

    if not missing:
        return "Great news! You already have everything you need for this meal plan."

    items = "\n".join(f"  - {item}" for item in missing)
    return f"Shopping list ({len(missing)} items to buy):\n{items}"
