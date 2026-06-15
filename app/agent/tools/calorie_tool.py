from langchain_core.tools import tool


@tool
def calculate_daily_calories(
    weight_kg: float,
    height_cm: float,
    age: int,
    goal: str,
) -> str:
    """
    Calculate how many calories a person needs per day using the
    Harris-Benedict formula, adjusted for their dietary goal.

    Args:
        weight_kg: body weight in kilograms
        height_cm: height in centimetres
        age:       age in years
        goal:      'weight_loss', 'muscle_gain', or 'maintenance'
    """
    # Step 1 — Basal Metabolic Rate (calories burned at rest)
    # Using the simplified gender-neutral Mifflin-St Jeor estimate
    bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5

    # Step 2 — multiply by activity factor (moderate activity assumed)
    maintenance = bmr * 1.55

    # Step 3 — adjust for goal
    if goal == "weight_loss":
        target = maintenance - 500
        advice = "A 500-calorie daily deficit leads to ~0.5 kg of fat loss per week."
    elif goal == "muscle_gain":
        target = maintenance + 300
        advice = "A 300-calorie surplus supports muscle growth when paired with strength training."
    else:
        target = maintenance
        advice = "Eating at maintenance keeps your current weight stable."

    return (
        f"Daily calorie target: {int(target)} kcal\n"
        f"Maintenance calories: {int(maintenance)} kcal\n"
        f"Tip: {advice}"
    )
