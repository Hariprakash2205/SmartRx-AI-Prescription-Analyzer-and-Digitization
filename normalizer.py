FREQUENCY_MAP = {
    "MORNING": "Once Daily (Morning)",
    "NIGHT": "Once Daily (Night)",
    "EVENING": "Once Daily (Evening)",
    "BD": "Twice Daily",
    "OD": "Once Daily",
    "TID": "Three Times Daily",
    "AFTER FOOD": "After Food",
    "BEFORE FOOD": "Before Food"
}

def normalize_frequency(freq: str):
    if not freq:
        return ""
    return FREQUENCY_MAP.get(freq.upper(), freq)

def normalize_dosage(dosage: str):
    if not dosage:
        return ""
    if dosage.isdigit():
        return f"{dosage} Tablet"
    return dosage
