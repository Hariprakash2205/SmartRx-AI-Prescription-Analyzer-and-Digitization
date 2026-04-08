from django.contrib import admin
from .models import Prescription, Medicine, Pharmacy
from .ocr import extract_text_from_file
from .nlp_utils import extract_medicines
from .normalizer import normalize_dosage, normalize_frequency
from .maps_utils import get_coordinates, find_nearby_pharmacies


class MedicineInline(admin.TabularInline):
    model = Medicine
    extra = 0


class PharmacyInline(admin.TabularInline):
    model = Pharmacy
    extra = 0
    readonly_fields = ("name", "address", "distance_km")


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'pincode', 'city', 'state')
    inlines = [MedicineInline, PharmacyInline]

    fields = (
        'user',
        'prescription_file',
        'pincode',
        'city',
        'state',
        'extracted_text',
    )

    def save_model(self, request, obj, form, change):
        # 1️⃣ SAVE FIRST
        super().save_model(request, obj, form, change)

        # ----------------------------
        # STEP 1: OCR
        # ----------------------------
        if obj.prescription_file and not obj.extracted_text:
            try:
                text = extract_text_from_file(obj.prescription_file.path)
                obj.extracted_text = text
                obj.save(update_fields=['extracted_text'])
            except Exception as e:
                print("OCR error:", e)
                return

        # ----------------------------
        # STEP 2: NLP → Medicines
        # ----------------------------
        if obj.extracted_text and not obj.medicines.exists():
            medicines = extract_medicines(obj.extracted_text)

            for med in medicines:
                Medicine.objects.create(
                    prescription=obj,
                    name=med.get("name", ""),
                    dosage=normalize_dosage(med.get("dosage", "")),
                    frequency=normalize_frequency(med.get("frequency", "")),
                    duration=med.get("duration", "")
                )
        # ----------------------------
        # STEP 3: USER LOCATION → PHARMACIES (GOOGLE MAPS)
        # ----------------------------
        # ❗ Run only if user entered location
        if not (obj.pincode or (obj.city and obj.state)):
            print("❌ No user location provided")
            return

        # ❗ Clear old pharmacies (important on re-save)
        obj.pharmacies.all().delete()

        # Priority: PINCODE > CITY+STATE
        if obj.pincode:
            location_query = f"{obj.pincode}, Tamil Nadu, India"
        else:
            location_query = f"{obj.city}, {obj.state}, India"

        print("📍 Google Maps location query:", location_query)

        lat, lon = get_coordinates(location_query)

        if not lat or not lon:
            print("❌ Google Maps geocoding failed")
            return

        print("📍 Coordinates:", lat, lon)

        pharmacies = find_nearby_pharmacies(lat, lon)

        if not pharmacies:
            print("❌ No pharmacies found via Google Maps")
            return

        for p in pharmacies[:3]:  # top 3 only
            Pharmacy.objects.create(
                prescription=obj,
                name=p.get("name", "Unknown Pharmacy"),
                address=p.get("address", "Address not available"),
                distance_km=p.get("distance", 0.0)
            )

        print("✅ Pharmacies saved successfully")
