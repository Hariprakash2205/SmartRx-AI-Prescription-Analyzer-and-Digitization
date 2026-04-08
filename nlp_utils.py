# prescriptions/nlp_utils.py

import re

# -----------------------------------------
# SECTION DETECTION
# -----------------------------------------

MED_START_KEYWORDS = [
    "MEDICATION",
    "MEDICINE NAME",
    "RX",
    "TAB",
    "CAP",
    "INHALER"
]

MED_STOP_KEYWORDS = [
    "ADVICE",
    "FOLLOW UP",
    "DIAGNOSTIC",
    "TEST",
    "NOTE",
    "DO NOT",
    "REFILL",
    "NEXT REVIEW"
]

DOSAGE_PATTERN = r"\b\d+(\.\d+)?\s*(MG|MCG|ML|G)\b"
DURATION_PATTERN = r"\b\d+\s*(DAY|DAYS|WEEK|WEEKS|MONTH|MONTHS)\b"
FREQ_PATTERN = r"\b(\d-\d-\d|\d-\d-\d-\d|ONCE|TWICE|THRICE|BEDTIME|NIGHT|MORNING)\b"

# -----------------------------------------
# HELPERS
# -----------------------------------------

def clean_line(line: str) -> str:
    line = line.upper()
    line = re.sub(r"[^A-Z0-9\s]", " ", line)
    line = re.sub(r"\s+", " ", line)
    return line.strip()


def is_med_start(line: str) -> bool:
    return any(k in line for k in MED_START_KEYWORDS)


def is_med_stop(line: str) -> bool:
    return any(k in line for k in MED_STOP_KEYWORDS)


def looks_like_medicine_name(line: str) -> bool:
    # Reject numeric-only or very short junk
    if len(line) < 4:
        return False
    if re.fullmatch(r"\d+", line):
        return False
    # Medicine names usually have letters
    return bool(re.search(r"[A-Z]{3,}", line))


# -----------------------------------------
# MAIN EXTRACTION
# -----------------------------------------

def extract_medicines(text: str):
    if not text:
        return []

    lines = [clean_line(l) for l in text.splitlines() if l.strip()]

    medicines = []
    in_med_section = False
    buffer = []

    # -------- Stage 1: isolate medication block --------
    for line in lines:
        if is_med_start(line):
            in_med_section = True

        if in_med_section:
            buffer.append(line)

        if in_med_section and is_med_stop(line):
            break

    # -------- Stage 2: parse medicines --------
    for i, line in enumerate(buffer):
        if not looks_like_medicine_name(line):
            continue

        dosage = ""
        frequency = ""
        duration = ""

        context = buffer[i:i+4]

        for c in context:
            if not dosage and re.search(DOSAGE_PATTERN, c):
                dosage = re.search(DOSAGE_PATTERN, c).group(0)

            if not frequency and re.search(FREQ_PATTERN, c):
                frequency = c.title()

            if not duration and re.search(DURATION_PATTERN, c):
                duration = re.search(DURATION_PATTERN, c).group(0).title()

        medicines.append({
            "name": line.title(),
            "dosage": dosage,
            "frequency": frequency,
            "duration": duration
        })

    return medicines
