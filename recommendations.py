# prescriptions/lifestyle/recommendations.py

def lifestyle_recommendations(diseases):
    tips = []

    for d in diseases:
        if d == "diabetes":
            tips.append("Walk 30 minutes daily and reduce sugar intake.")
        elif d == "hypertension":
            tips.append("Reduce salt intake and practice stress management.")
        elif d == "asthma":
            tips.append("Avoid polluted areas and practice breathing exercises.")
        elif d == "thyroid":
            tips.append("Maintain regular sleep cycle and balanced diet.")

    if not tips:
        tips.append("Maintain a healthy lifestyle with regular exercise.")

    return tips
