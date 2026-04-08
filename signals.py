# prescriptions/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Prescription
from .services import process_prescription


@receiver(post_save, sender=Prescription)
def run_prescription_pipeline(sender, instance, created, **kwargs):
    """
    Automatically run OCR + NLP when a prescription is saved
    """
    if instance.prescription_file:
        process_prescription(instance)
