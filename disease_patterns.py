# prescriptions/ai/disease_patterns.py

DISEASE_PATTERNS = {
    "diabetes": {
        "medicines": ["metformin", "insulin", "glimepiride"],
        "confidence": 85
    },
    "hypertension": {
        "medicines": ["amlodipine", "losartan", "atenolol"],
        "confidence": 80
    },
    "thyroid": {
        "medicines": ["levothyroxine"],
        "confidence": 75
    },
    "asthma": {
        "medicines": ["salbutamol", "budesonide"],
        "confidence": 70
    }
}


def detect_diseases(medicine_names):
    """
    medicine_names: list of medicine name strings
    returns: list of dicts with disease & confidence
    """
    detected = []

    meds = [m.lower() for m in medicine_names]

    for disease, data in DISEASE_PATTERNS.items():
        if any(med in meds for med in data["medicines"]):
            detected.append({
                "disease": disease,
                "confidence": data["confidence"]
            })

    return detected
