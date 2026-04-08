from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


# ===============================
# USER REGISTER FORM
# ===============================
class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]


# ===============================
# DOCTOR REGISTER FORM
# ===============================
class DoctorRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    hospital = forms.CharField(max_length=200, required=True)

    class Meta:
        model = User
        fields = ["username", "hospital", "email", "password1", "password2"]