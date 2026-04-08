# prescriptions/lifestyle/diet_plan.py

def generate_diet_plan(bmi):
    if bmi < 25:
        return "Maintain balanced diet with fruits, vegetables, and proteins."

    elif bmi < 30:
        return (
            "Reduce sugar & carbs. Eat more vegetables, fruits, lean protein. "
            "Avoid junk food."
        )

    else:
        return (
            "Strict calorie-controlled diet. Avoid sugar, fried foods. "
            "Focus on vegetables, protein, and hydration."
        )


def generate_exercise_plan(bmi):
    if bmi < 25:
        return "30 minutes walking + light stretching daily."

    elif bmi < 30:
        return "45 minutes brisk walking + basic cardio exercises."

    else:
        return (
            "Low-impact walking, yoga, and gradual cardio. "
            "Avoid high-impact exercises initially."
        )
