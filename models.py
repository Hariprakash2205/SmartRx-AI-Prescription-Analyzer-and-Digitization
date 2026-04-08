from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver


# =====================================================
# 👤 USER PROFILE (ROLE SYSTEM - NEW)
# =====================================================

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("USER", "User"),
        ("DOCTOR", "Doctor"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="USER")
    hospital = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"


# Automatically create profile when user is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)


# =====================================================
# CORE MODELS
# =====================================================

class Prescription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    prescription_file = models.FileField(upload_to='prescriptions/')
    extracted_text = models.TextField(blank=True, null=True)

    # 📍 Location
    pincode = models.CharField(max_length=10, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)

    # ⏱ Upload metadata
    uploaded_at = models.DateTimeField(auto_now_add=True)

    # 🧠 AI-EXTRACTED PRESCRIPTION DATE
    prescription_date = models.DateField(
        blank=True,
        null=True,
        help_text="Date extracted from prescription using OCR"
    )

    # 🔒 AI Initial Validity Decision
    is_valid = models.BooleanField(default=True)

    reuse_status = models.CharField(
        max_length=20,
        choices=[
            ("SAFE", "Safe to Use"),
            ("WARNING", "Needs Doctor Validation"),
            ("BLOCKED", "Do Not Reuse"),
        ],
        default="SAFE"
    )

    validity_reason = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    # 🤖 AI CONFIDENCE SYSTEM
    ai_confidence = models.FloatField(default=0.0)

    # 🔄 TWO-STAGE WORKFLOW SYSTEM
    workflow_status = models.CharField(
        max_length=30,
        choices=[
            ("AI_COMPLETED", "AI Analysis Completed"),
            ("AWAITING_DOCTOR", "Awaiting Doctor Review"),
            ("FINALIZED", "Final Decision Locked"),
        ],
        default="AI_COMPLETED"
    )

    # Final clinically validated decision
    final_decision = models.CharField(
        max_length=20,
        choices=[
            ("SAFE", "Safe to Use"),
            ("WARNING", "Needs Doctor Validation"),
            ("BLOCKED", "Do Not Reuse"),
        ],
        blank=True,
        null=True
    )

    # 👨‍⚕️ HUMAN VALIDATION / OVERRIDE
    human_override = models.BooleanField(default=False)
    override_reason = models.TextField(blank=True, null=True)
    manually_verified = models.BooleanField(default=False)
    verified_by = models.CharField(max_length=100, blank=True, null=True)
    verified_at = models.DateTimeField(blank=True, null=True)

    # SAVE LOGIC (UNCHANGED OCR LOGIC)
    def save(self, *args, **kwargs):
        from .services import process_prescription

        is_new_file = False

        if self.pk:
            old = Prescription.objects.filter(pk=self.pk).first()
            if old and old.prescription_file != self.prescription_file:
                is_new_file = True
        else:
            is_new_file = True

        super().save(*args, **kwargs)

        # Run OCR only on new file upload
        if is_new_file and not self.extracted_text:
            process_prescription(self)

    def __str__(self):
        return f"Prescription {self.id} - {self.user.username}"


# =====================================================
# MEDICINE MODEL
# =====================================================

class Medicine(models.Model):
    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name='medicines'
    )
    name = models.CharField(max_length=255)
    dosage = models.CharField(max_length=100, blank=True, null=True)
    frequency = models.CharField(max_length=100, blank=True, null=True)
    duration = models.CharField(max_length=50, blank=True, null=True)

    risk_level = models.CharField(
        max_length=10,
        choices=[("LOW", "LOW"), ("MEDIUM", "MEDIUM"), ("HIGH", "HIGH")],
        default="LOW"
    )

    def __str__(self):
        return self.name


# =====================================================
# PHARMACY MODEL
# =====================================================

class Pharmacy(models.Model):
    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name="pharmacies"
    )
    name = models.CharField(max_length=255)
    address = models.TextField()
    distance_km = models.FloatField()

    stock_status = models.CharField(
        max_length=20,
        choices=[
            ("IN_STOCK", "In Stock"),
            ("LIMITED", "Limited Stock"),
            ("OUT", "Out of Stock"),
        ],
        default="IN_STOCK"
    )

    available_medicines = models.TextField(
        blank=True,
        null=True,
        help_text="Comma-separated list of medicines available"
    )

    def __str__(self):
        return f"{self.name} ({self.distance_km} km)"


# =====================================================
# AI / HEALTH INTELLIGENCE
# =====================================================

class DetectedDisease(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name="detected_diseases"
    )
    disease_name = models.CharField(max_length=100)
    confidence_score = models.IntegerField()
    detected_at = models.DateTimeField(auto_now_add=True)


class HealthRiskScore(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name="risk_scores"
    )
    score = models.IntegerField()
    risk_level = models.CharField(max_length=10)
    explanation = models.TextField()
    calculated_at = models.DateTimeField(auto_now_add=True)


# =====================================================
# LIFESTYLE & FITNESS
# =====================================================

class LifestyleProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    height_cm = models.FloatField()
    weight_kg = models.FloatField()
    blood_pressure = models.CharField(max_length=20, blank=True, null=True)
    heart_rate = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)


class BMIRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    bmi_value = models.FloatField()
    category = models.CharField(max_length=50)
    recorded_at = models.DateTimeField(auto_now_add=True)


class WeightLossPlan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    bmi = models.FloatField()
    target_weight = models.FloatField()
    diet_plan = models.TextField()
    exercise_plan = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)