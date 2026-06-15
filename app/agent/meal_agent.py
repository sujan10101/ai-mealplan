from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from app.config import settings
from app.agent.tools.nutrition_tool import search_food_nutrition
from app.agent.tools.calorie_tool import calculate_daily_calories
from app.agent.tools.shopping_tool import generate_shopping_list

SYSTEM_PROMPT = """
You are a professional nutritionist and meal planning expert.

Your job is to create a personalized 7-day meal plan based on the user's
dietary goal and the ingredients they already have at home.

Always follow these steps in order:
1. Use calculate_daily_calories to figure out the user's daily calorie target.
2. Use search_food_nutrition to look up nutrition facts for their pantry items.
3. Build a 7-day plan (breakfast, lunch, dinner each day) that fits their goal.
4. Use generate_shopping_list to tell them what to buy for missing ingredients.
5. Return the full meal plan and shopping list in a clear, readable format.

Keep meals simple and practical. Label each day clearly (Day 1, Day 2, …).
"""


def generate_meal_plan(
    dietary_goal: str,
    pantry_items: list[str],
    weight_kg: float = 70,
    height_cm: float = 170,
    age: int = 30,
) -> str:
    """
    Generate a 7-day meal plan using the LangChain AI agent.

    The agent decides which tools to call and in what order.
    We just give it the tools and the user's request.
    """
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        max_tokens=1500,
        api_key=settings.OPENAI_API_KEY,
    )

    # create_agent is the LangChain 1.x way to build a tool-calling agent
    agent = create_agent(
        model=llm,
        tools=[search_food_nutrition, calculate_daily_calories, generate_shopping_list],
        system_prompt=SYSTEM_PROMPT,
    )

    pantry_str = ", ".join(pantry_items)

    user_message = f"""
    Please create a 7-day meal plan for me.

    My dietary goal : {dietary_goal}
    My pantry items : {pantry_str}
    My weight       : {weight_kg} kg
    My height       : {height_cm} cm
    My age          : {age} years

    Please calculate my calorie needs, look up nutrition info for my pantry items,
    build the 7-day meal plan, and give me a shopping list for anything missing.
    """

    # LangChain 1.x agents take messages and return messages
    result = agent.invoke({"messages": [("human", user_message)]})

    # The last message in the list is the agent's final answer
    return result["messages"][-1].content
