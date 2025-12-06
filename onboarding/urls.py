from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Step 1: Registration Page
    path('', views.register_step1, name='register'),
    
    # Verification Link
    path('verify/<uidb64>/<token>/', views.verify_email, name='verify_email'),
    
    # Step 2 & 3: The Wizard Page
    path('setup-profile/', views.onboarding_wizard, name='onboarding_step2'),
    
        # Dashboard Page
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile_settings, name='profile'),
    path('team/', views.team_view, name='team'),
    path('logout/', views.logout_view, name='logout'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
]