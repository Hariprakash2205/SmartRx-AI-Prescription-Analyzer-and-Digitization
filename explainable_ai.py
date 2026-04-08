# prescriptions/ai/explainable_ai.py

def generate_explanation(risk_level, reasons):
    explanation = f"Risk Level: {risk_level}\n\nReasons:\n"

    for r in reasons:
        explanation += f"- {r}\n"

    explanation += (
        "\nNote: This is an AI-assisted assessment and not a medical diagnosis."
    )

    return explanation
