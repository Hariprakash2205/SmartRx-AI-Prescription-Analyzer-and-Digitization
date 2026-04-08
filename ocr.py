# prescriptions/ocr.py

import os
import cv2
import pytesseract
import re
import numpy as np
from pdf2image import convert_from_path

# macOS Tesseract path
os.environ["PATH"] += os.pathsep + "/opt/homebrew/bin"
os.environ["TESSDATA_PREFIX"] = "/opt/homebrew/share/tessdata"


def _clean_text(text):
    """Light, safe cleanup (no aggressive filtering)"""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


def _ocr_printed(gray):
    """OCR optimized for PRINTED text"""
    config = "--oem 3 --psm 4 -l eng"
    return pytesseract.image_to_string(gray, config=config)


def _ocr_handwritten(gray):
    """OCR optimized for HANDWRITTEN text"""

    denoised = cv2.fastNlMeansDenoising(gray, h=30)

    thresh = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        10,
    )

    kernel = np.ones((2, 2), np.uint8)
    processed = cv2.dilate(thresh, kernel, iterations=1)

    config = "--oem 3 --psm 6 -l eng"
    return pytesseract.image_to_string(processed, config=config)


def _text_quality_score(text):
    """Heuristic to estimate OCR quality"""
    if not text:
        return 0

    words = text.split()
    alpha_chars = sum(c.isalpha() for c in text)
    return len(words) + alpha_chars * 0.01


def _ocr_image(img):
    """Runs both OCR strategies on an image and picks best"""

    img = cv2.resize(img, None, fx=1.3, fy=1.3, interpolation=cv2.INTER_CUBIC)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    printed_text = _clean_text(_ocr_printed(gray))
    handwritten_text = _clean_text(_ocr_handwritten(gray))

    score_printed = _text_quality_score(printed_text)
    score_handwritten = _text_quality_score(handwritten_text)

    print(
        "🧪 OCR Quality Scores | Printed:", score_printed,
        "| Handwritten:", score_handwritten
    )

    if score_handwritten > score_printed:
        print("✍️ Using HANDWRITTEN OCR output")
        return handwritten_text

    print("🖨️ Using PRINTED OCR output")
    return printed_text


def extract_text_from_file(file_path):
    """
    Adaptive OCR for MEDICAL PRESCRIPTIONS
    ✔ Image
    ✔ PDF
    ✔ Printed
    ✔ Handwritten
    """

    try:
        # ---------------- PDF SUPPORT ----------------
        if file_path.lower().endswith(".pdf"):
            print("📄 PDF detected, converting to images")
            pages = convert_from_path(file_path)
            full_text = ""

            for page in pages:
                img = cv2.cvtColor(np.array(page), cv2.COLOR_RGB2BGR)
                full_text += "\n" + _ocr_image(img)

            return _clean_text(full_text)

        # ---------------- IMAGE SUPPORT ----------------
        img = cv2.imread(file_path)
        if img is None:
            print("❌ OpenCV failed to read image:", file_path)
            return ""

        return _ocr_image(img)

    except Exception as e:
        print("OCR ERROR:", e)
        return ""
