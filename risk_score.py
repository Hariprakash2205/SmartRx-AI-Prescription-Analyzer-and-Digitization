# prescriptions/ai/risk_score.py

def calculate_health_risk(medicines, diseases, bmi=None, missed_doses=0):
    score = 0
    reasons = []

    # Multiple medicines
    if len(medicines) > 5:
        score += 15
        reasons.append("Multiple medicines detected")

    # High-risk drugs
    for med in medicines:
        if med.risk_level == "HIGH":
            score += 25
            reasons.append(f"High-risk medicine: {med.name}")
            break

    # Chronic disease
    if diseases:
        score += 20
        reasons.append("Chronic disease detected")

    # Missed doses
    if missed_doses > 2:
        score += 15
        reasons.append("Low medication adherence")

    # BMI risk
    if bmi and bmi >= 30:
        score += 15
        reasons.append("Obesity risk detected")

    score = min(score, 100)

    if score < 30:
        level = "LOW"
    elif score < 60:
        level = "MEDIUM"
    else:
        level = "HIGH"

    return score, level, reasons
