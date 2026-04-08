from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.http import JsonResponse
from django.utils import timezone
from django.contrib.auth.models import Group
from django.shortcuts import render, redirect

from .forms import UserRegisterForm, DoctorRegisterForm
from .pharmacy_utils.pharmacy_simulation import simulate_stock

import os
import joblib  # type: ignore
import numpy as np

from .models import (
    Prescription, Medicine,
    DetectedDisease, HealthRiskScore,
    BMIRecord, WeightLossPlan, Pharmacy
)

from .services import process_prescription

# AI & lifestyle imports
from .ai.disease_patterns import detect_diseases
from .ai.risk_score import calculate_health_risk
from .ai.explainable_ai import generate_explanation
from .lifestyle.bmi import calculate_bmi
from .lifestyle.diet_plan import generate_diet_plan, generate_exercise_plan
from .lifestyle.recommendations import lifestyle_recommendations
from .assistant.multilingual_chat import chat_response
from .assistant.medicine_info import MEDICINE_INFO


# =====================================================
# REGISTER
# =====================================================
def register_view(request):
    role = request.GET.get("role")

    if role == "doctor":
        form = DoctorRegisterForm(request.POST or None)
    else:
        form = UserRegisterForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            user = form.save()

            if role == "doctor":
                user.userprofile.role = "DOCTOR"
                user.userprofile.hospital = form.cleaned_data.get("hospital")
                user.userprofile.save()

                group = Group.objects.get(name="Doctor")
            else:
                user.userprofile.role = "USER"
                user.userprofile.save()

                group = Group.objects.get(name="User")

            user.groups.add(group)

            login(request, user)
            return redirect("dashboard")

    return render(request, "registration/register.html", {
        "form": form,
        "role": role
    })

def landing_page(request):
    if request.user.is_authenticated:
        return redirect("home")
    return render(request, "prescriptions/landing.html")
# =====================================================
# HOME
# =====================================================
@login_required
def home(request):
    return render(request, "prescriptions/home.html")

# =====================================================
# UPLOAD PRESCRIPTION
# =====================================================
@login_required
def upload_prescription(request):
    if request.method == "POST":
        file = request.FILES.get("prescription_file")

        if file:
            prescription = Prescription.objects.create(
                user=request.user,
                prescription_file=file,
                pincode=request.POST.get("pincode"),
                city=request.POST.get("city"),
                state=request.POST.get("state"),
            )

            process_prescription(prescription)
            return redirect("dashboard")

    return render(request, "prescriptions/upload.html")


# =====================================================
# DASHBOARD (AI + ML + PHARMACY SIMULATION)
# =====================================================
@login_required
def dashboard(request):
    prescription = Prescription.objects.filter(
        user=request.user
    ).order_by("-id").first()

    if not prescription:
        return render(request, "prescriptions/dashboard.html", {
            "prescription": None
        })

    medicines = prescription.medicines.all()
    medicine_names = [m.name for m in medicines]

    # ---------------- Disease Detection ----------------
    diseases = detect_diseases(medicine_names)

    DetectedDisease.objects.filter(
        prescription=prescription
    ).delete()

    for d in diseases:
        DetectedDisease.objects.create(
            user=request.user,
            prescription=prescription,
            disease_name=d["disease"],
            confidence_score=d["confidence"]
        )

    # ---------------- Risk Score ----------------
    score, level, reasons = calculate_health_risk(medicines, diseases)

    explanation = generate_explanation(level, reasons)

    HealthRiskScore.objects.create(
        user=request.user,
        prescription=prescription,
        score=score,
        risk_level=level,
        explanation=explanation
    )

    # ======================================================
    # ML CONFIDENCE MODEL
    # ======================================================
    try:
        model_path = os.path.join("prescriptions", "ai", "confidence_model.pkl")
        scaler_path = os.path.join("prescriptions", "ai", "confidence_scaler.pkl")

        model = joblib.load(model_path)
        scaler = joblib.load(scaler_path)

        if diseases:
            avg_disease_conf = sum(d["confidence"] for d in diseases) / len(diseases)
            disease_conf_value = avg_disease_conf / 100
        else:
            disease_conf_value = 0.5

        features = np.array([[
            score,
            disease_conf_value,
            medicines.count(),
            1 if prescription.prescription_date else 0
        ]])

        features_scaled = scaler.transform(features)

        probability = model.predict_proba(features_scaled)[0][1]
        confidence = round(probability * 100, 2)

    except Exception:
        confidence = 50.0

    prescription.ai_confidence = confidence

    if prescription.workflow_status == "AI_COMPLETED":
        prescription.workflow_status = "AWAITING_DOCTOR"

    prescription.save(update_fields=["ai_confidence", "workflow_status"])

    # ======================================================
    # SMART PHARMACY STOCK SIMULATION
    # ======================================================
    pharmacies = prescription.pharmacies.all()

    for pharmacy in pharmacies:
        if not pharmacy.available_medicines:
            status, available = simulate_stock(medicine_names)
            pharmacy.stock_status = status
            pharmacy.available_medicines = available
            pharmacy.save(update_fields=["stock_status", "available_medicines"])

    lifestyle_tips = lifestyle_recommendations(
        [d["disease"] for d in diseases]
    )

    return render(request, "prescriptions/dashboard.html", {
        "prescription": prescription,
        "medicines": medicines,
        "pharmacies": pharmacies,
        "diseases": diseases,
        "risk_score": score,
        "risk_level": level,
        "explanation": explanation,
        "lifestyle_tips": lifestyle_tips,
    })


# =====================================================
# DOCTOR VALIDATION
# =====================================================
@login_required
def override_decision(request, prescription_id):
    prescription = Prescription.objects.get(
        id=prescription_id,
        user=request.user
    )

    if request.method == "POST":

        if prescription.workflow_status == "FINALIZED":
            return redirect("dashboard")

        new_status = request.POST.get("new_status")
        reason = request.POST.get("reason")

        if new_status == prescription.reuse_status:
            prescription.ai_confidence = min(prescription.ai_confidence + 5, 100)
            prescription.human_override = False
        else:
            prescription.ai_confidence = max(prescription.ai_confidence - 10, 50)
            prescription.human_override = True

        prescription.final_decision = new_status
        prescription.override_reason = reason
        prescription.workflow_status = "FINALIZED"

        prescription.manually_verified = True
        prescription.verified_by = request.user.username
        prescription.verified_at = timezone.now()

        prescription.save()

    return redirect("dashboard")


# =====================================================
# BODY BALANCE
# =====================================================
@login_required
def weight_loss(request):
    context = {}

    if request.method == "POST":
        height = float(request.POST.get("height"))
        weight = float(request.POST.get("weight"))

        bmi, category = calculate_bmi(weight, height)
        height_m = height / 100

        min_weight = round(18.5 * (height_m ** 2), 1)
        max_weight = round(24.9 * (height_m ** 2), 1)

        health_score = 100 - abs(22 - bmi) * 4
        health_score = max(0, min(round(health_score, 1), 100))

        if 85 <= health_score <= 100:
            risk_level = "Healthy"
            intensity_level = "Low Intensity"
            guided_workout = [
                "Light Jogging – 10 minutes",
                "Stretching – 5 minutes",
                "Bodyweight Squats – 15 reps",
                "Plank – 30 seconds"
            ]
        elif 60 <= health_score <= 84:
            risk_level = "Moderate"
            intensity_level = "Moderate Intensity"
            guided_workout = [
                "Brisk Walking – 10 minutes",
                "Push-ups – 15 reps",
                "Squats – 20 reps",
                "Mountain Climbers – 20 reps",
                "Plank – 45 seconds"
            ]
        else:
            risk_level = "Risky Health Condition"
            intensity_level = "High Intensity"
            guided_workout = [
                "Jumping Jacks – 40 reps",
                "Burpees – 15 reps",
                "High Knees – 45 seconds",
                "Push-ups – 20 reps",
                "Plank – 60 seconds"
            ]

        if bmi > 25:
            target_weight = max_weight
        elif bmi < 18.5:
            target_weight = min_weight
        else:
            target_weight = weight

        BMIRecord.objects.create(
            user=request.user,
            bmi_value=bmi,
            category=category
        )

        diet = generate_diet_plan(bmi)
        exercise = generate_exercise_plan(bmi)

        WeightLossPlan.objects.create(
            user=request.user,
            bmi=bmi,
            target_weight=target_weight,
            diet_plan=diet,
            exercise_plan=exercise
        )

        context = {
            "bmi": bmi,
            "category": category,
            "diet": diet,
            "exercise": exercise,
            "health_score": health_score,
            "risk_level": risk_level,
            "intensity_level": intensity_level,
            "min_weight": min_weight,
            "max_weight": max_weight,
            "target_weight": target_weight,
            "guided_workout": guided_workout
        }

    return render(request, "prescriptions/weight_loss.html", context)


# =====================================================
# ASK SMARTRX
# =====================================================
@login_required
def ask_smartrx(request):
    return render(request, "prescriptions/ask_smartrx.html")


# =====================================================
# CHAT API
# =====================================================
@login_required
def health_chat(request):
    message = request.GET.get("message", "").lower()

    prescription = Prescription.objects.filter(
        user=request.user
    ).order_by("-id").first()

    if any(k in message for k in ["medicine", "medicines", "prescription", "uploaded"]):
        if prescription and prescription.medicines.exists():
            meds = prescription.medicines.values_list("name", flat=True)
            reply = "Your uploaded prescription contains:\n"
            reply += "\n".join([f"• {m}" for m in meds])
        else:
            reply = "I couldn't find medicines in your uploaded prescription."
        return JsonResponse({"response": reply})

    for med, info in MEDICINE_INFO.items():
        if med in message:
            reply = (
                f"{med.capitalize()} is used for:\n"
                f"{info['use']}\n\n"
                f"Note: {info['note']}\n\n"
                "⚠️ Always follow your doctor's advice."
            )
            return JsonResponse({"response": reply})

    reply = chat_response(message, "en")
    return JsonResponse({"response": reply})