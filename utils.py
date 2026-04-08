# prescriptions/utils.py

import re
from datetime import datetime
from django.utils import timezone


# -------------------------------------------------
# DATE EXTRACTION FROM OCR TEXT (ROBUST + FINAL)
# -------------------------------------------------

DATE_PATTERNS = [
    r"(?:PRESCRIPTION|DATE)[:\s]*?(\d{1,2})[-\s](JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)[-\s](\d{4})",
    r"\b(\d{1,2})[-\s](JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)[-\s](\d{4})\b",
    r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b",
    r"\b(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\s(\d{1,2}),?\s*(\d{4})\b",
]

MONTH_MAP = {
    "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4,
    "MAY": 5, "JUN": 6, "JUL": 7, "AUG": 8,
    "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12
}


def extract_prescription_date(text: str):
    if not text:
        return None

    text = text.upper()

    for pattern in DATE_PATTERNS:
        match = re.search(pattern, text)
        if not match:
            continue

        try:
            a, b, c = match.groups()

            # Day-Month-Year (10-Dec-2025)
            if b.isalpha():
                return datetime(int(c), MONTH_MAP[b], int(a)).date()

            # Numeric (10/12/2025)
            if a.isdigit() and b.isdigit():
                return datetime(int(c), int(b), int(a)).date()

            # Month-Day-Year (Dec 10, 2025)
            if a.isalpha():
                return datetime(int(c), MONTH_MAP[a], int(b)).date()

        except Exception:
            continue

    return None


# -------------------------------------------------
# PRESCRIPTION VALIDITY LOGIC (FINAL)
# -------------------------------------------------

def evaluate_prescription_validity(prescription_date, uploaded_at):
    if not prescription_date:
        return {
            "is_valid": False,
            "status": "BLOCKED",
            "reason": "Prescription date missing or unreadable"
        }

    uploaded_at = uploaded_at or timezone.now()
    age_days = (uploaded_at.date() - prescription_date).days

    if age_days < 0:
        return {
            "is_valid": False,
            "status": "WARNING",
            "reason": "Invalid future prescription date"
        }

    if age_days <= 180:
        return {
            "is_valid": True,
            "status": "SAFE",
            "reason": "Prescription is within 6 months"
        }

    if age_days <= 300:
        return {
            "is_valid": True,
            "status": "WARNING",
            "reason": "Prescription is between 6 and 10 months old"
        }

    return {
        "is_valid": False,
        "status": "BLOCKED",
        "reason": "Prescription is older than 10 months"
    }


# -------------------------------------------------
# HIGH-LEVEL HELPER (USED BY services.py)
# -------------------------------------------------

def compute_prescription_status(extracted_text, uploaded_at):
    prescription_date = extract_prescription_date(extracted_text)
    return evaluate_prescription_validity(prescription_date, uploaded_at)
