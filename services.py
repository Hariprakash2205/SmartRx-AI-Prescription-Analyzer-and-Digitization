# prescriptions/services.py

from django.utils import timezone

from .ocr import extract_text_from_file
from .nlp_utils import extract_medicines
from .normalizer import normalize_dosage, normalize_frequency
from .maps_utils import get_coordinates, find_nearby_pharmacies
from .models import Medicine, Pharmacy

# ✅ VALIDITY ENGINE (NO LOGIC DUPLICATION)
from .utils import compute_prescription_status


def process_prescription(prescription):
    """
    OCR → NLP → Pharmacies → Phase-1 Validity Check
    """

    print("\n🔥 process_prescription CALLED")
    print("📄 Prescription ID:", prescription.id)
    print("📂 File path:", prescription.prescription_file.path)

    # -------------------------------------------------
    # OCR (ALWAYS RUN & ALWAYS SAVE RESULT)
    # -------------------------------------------------
    text = ""

    if prescription.prescription_file:
        try:
            text = extract_text_from_file(prescription.prescription_file.path)
        except Exception as e:
            print("❌ OCR EXCEPTION:", e)
            text = ""

    print("\n========== OCR DEBUG ==========")
    print("OCR TEXT LENGTH:", len(text))
    print("OCR TEXT CONTENT:\n", text)
    print("================================\n")

    # 🔒 ALWAYS persist extracted_text
    prescription.extracted_text = text or ""
    prescription.save(update_fields=["extracted_text"])

    # -------------------------------------------------
    # NLP (RUN ONLY IF OCR HAS CONTENT)
    # -------------------------------------------------
    prescription.medicines.all().delete()

    if prescription.extracted_text.strip():
        medicines = extract_medicines(prescription.extracted_text)

        print("========== NLP OUTPUT ==========")
        print("Medicines extracted:", medicines)
        print("================================")

        for med in medicines:
            Medicine.objects.create(
                prescription=prescription,
                name=med["name"],
                dosage=normalize_dosage(med.get("dosage", "")),
                frequency=normalize_frequency(med.get("frequency", "")),
                duration=med.get("duration", "")
            )
    else:
        print("⚠️ NLP SKIPPED — extracted_text is empty")

    # -------------------------------------------------
    # PHARMACIES
    # -------------------------------------------------
    prescription.pharmacies.all().delete()

    location_query = None
    if prescription.pincode:
        location_query = f"{prescription.pincode}, India"
    elif prescription.city and prescription.state:
        location_query = f"{prescription.city}, {prescription.state}, India"

    pharmacies = []

    if location_query:
        lat, lon = get_coordinates(location_query)
        if lat and lon:
            pharmacies = find_nearby_pharmacies(lat, lon)

    if not pharmacies:
        pharmacies = [{
            "name": "Nearby Medical Store",
            "address": prescription.city or "Local Area",
            "distance_km": 2.0
        }]

    for p in pharmacies[:3]:
        Pharmacy.objects.create(
            prescription=prescription,
            name=p["name"],
            address=p["address"],
            distance_km=p["distance_km"]
        )

    # -------------------------------------------------
    # 🔒 PHASE 1: ADVANCED PRESCRIPTION VALIDITY (FIXED)
    # -------------------------------------------------
    validity = compute_prescription_status(
    extracted_text=prescription.extracted_text,
    uploaded_at=prescription.uploaded_at
)


    prescription.is_valid = validity["is_valid"]
    prescription.reuse_status = validity["status"]
    prescription.validity_reason = validity["reason"]

    prescription.save(update_fields=[
        "is_valid",
        "reuse_status",
        "validity_reason"
    ])

    print(
        f"🛡️ Prescription Validity Updated | "
        f"Status: {validity['status']} | "
        f"Reason: {validity['reason']}"
    )

    print("✅ process_prescription COMPLETED\n")
