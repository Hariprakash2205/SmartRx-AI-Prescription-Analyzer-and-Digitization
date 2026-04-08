from django.urls import path
from . import views
from .views import register_view

urlpatterns = [
    path('', views.landing_page, name='landing'),
path('home/', views.home, name='home'),

    path('upload/', views.upload_prescription, name='upload'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # HUMAN-IN-THE-LOOP OVERRIDE
    path(
        'override/<int:prescription_id>/',
        views.override_decision,
        name='override_decision'
    ),

    path('weight-loss/', views.weight_loss, name='weight_loss'),

    path("register/", register_view, name="register"),

    path('ask-smartrx/', views.ask_smartrx, name='ask_smartrx'),

    path('health-chat/', views.health_chat, name='health_chat'),
]