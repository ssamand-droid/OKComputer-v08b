"""
URL configuration for accounts app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    LoginView, LogoutView, UserRegistrationView,
    UserProfileView, CustomerProfileView, TechnicianProfileView,
    VerificationRequestView, VerificationRequestStatusView,
    VerificationDocumentView, VerificationDocumentListView,
    AdminVerificationRequestListView, AdminVerificationRequestDetailView,
    TechnicianSkillView, TechnicianSkillListView,
    PasswordChangeView, PasswordResetRequestView, PasswordResetConfirmView,
    me, health_check
)

app_name = 'accounts'

urlpatterns = [
    # Authentication
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('register/', UserRegistrationView.as_view(), name='register'),
    path('me/', me, name='me'),
    
    # Profile management
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('customer-profile/', CustomerProfileView.as_view(), name='customer-profile'),
    path('technician-profile/', TechnicianProfileView.as_view(), name='technician-profile'),
    
    # Verification
    path('verification/request/', VerificationRequestView.as_view(), name='verification-request'),
    path('verification/status/', VerificationRequestStatusView.as_view(), name='verification-status'),
    path('verification/documents/', VerificationDocumentListView.as_view(), name='verification-documents'),
    path('verification/documents/upload/', VerificationDocumentView.as_view(), name='verification-upload'),
    
    # Admin verification
    path('admin/verification/', AdminVerificationRequestListView.as_view(), name='admin-verification-list'),
    path('admin/verification/<int:pk>/', AdminVerificationRequestDetailView.as_view(), name='admin-verification-detail'),
    
    # Skills
    path('technician/skills/', TechnicianSkillListView.as_view(), name='technician-skills'),
    path('technician/skills/add/', TechnicianSkillView.as_view(), name='technician-skills-add'),
    
    # Password management
    path('password/change/', PasswordChangeView.as_view(), name='password-change'),
    path('password/reset/', PasswordResetRequestView.as_view(), name='password-reset'),
    path('password/reset/confirm/<str:uidb64>/<str:token>/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    
    # Health check
    path('health/', health_check, name='health-check'),
]