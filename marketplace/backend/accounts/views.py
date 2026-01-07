"""
Account views for the marketplace.

This module contains all views related to user accounts, authentication,
profile management, and verification.
"""

from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login, logout
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import (
    CustomUser, CustomerProfile, TechnicianProfile,
    VerificationRequest, VerificationDocument, TechnicianSkill
)
from .serializers import (
    CustomTokenObtainPairSerializer, UserRegistrationSerializer,
    UserSerializer, CustomerProfileSerializer, TechnicianProfileSerializer,
    VerificationDocumentSerializer, VerificationRequestSerializer,
    AdminVerificationRequestSerializer, PasswordChangeSerializer,
    PasswordResetRequestSerializer, PasswordResetConfirmSerializer,
    TechnicianSkillSerializer
)
from utils.permissions import IsOwner, IsTechnician, IsCustomer


class LoginView(generics.GenericAPIView):
    """Custom login view with JWT tokens."""
    
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [permissions.AllowAny]
    
    @swagger_auto_schema(
        operation_description="Login with email and password to get JWT tokens",
        request_body=CustomTokenObtainPairSerializer,
        responses={200: "JWT tokens with user data"}
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Get the user and login
        user = serializer.user
        login(request, user)
        
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class LogoutView(generics.GenericAPIView):
    """Logout view to blacklist refresh token."""
    
    permission_classes = [permissions.IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Logout and blacklist refresh token",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'refresh_token': openapi.Schema(type=openapi.TYPE_STRING)
            }
        ),
        responses={200: "Successfully logged out"}
    )
    def post(self, request, *args, **kwargs):
        try:
            refresh_token = request.data.get('refresh_token')
            token = RefreshToken(refresh_token)
            token.blacklist()
            logout(request)
            return Response(
                {'detail': _('Successfully logged out.')},
                status=status.HTTP_200_OK
            )
        except Exception:
            return Response(
                {'detail': _('Invalid token.')},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserRegistrationView(generics.CreateAPIView):
    """User registration view."""
    
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    @swagger_auto_schema(
        operation_description="Register a new user",
        request_body=UserRegistrationSerializer,
        responses={201: "User created successfully"}
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Create profile based on user type
        if user.user_type == CustomUser.UserType.CUSTOMER:
            CustomerProfile.objects.create(user=user)
        else:
            TechnicianProfile.objects.create(user=user)
        
        # Send welcome email
        self.send_welcome_email(user)
        
        return Response(
            {
                'detail': _('User created successfully.'),
                'user_id': user.id,
                'email': user.email
            },
            status=status.HTTP_201_CREATED
        )
    
    def send_welcome_email(self, user):
        """Send welcome email to new user."""
        subject = _('Welcome to Marketplace')
        message = render_to_string('accounts/welcome_email.html', {
            'user': user,
            'site_name': 'Marketplace',
        })
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])


class UserProfileView(generics.RetrieveUpdateAPIView):
    """User profile view."""
    
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    
    def get_object(self):
        return self.request.user


class CustomerProfileView(generics.RetrieveUpdateAPIView):
    """Customer profile view."""
    
    serializer_class = CustomerProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsCustomer, IsOwner]
    
    def get_object(self):
        return self.request.user.customer_profile


class TechnicianProfileView(generics.RetrieveUpdateAPIView):
    """Technician profile view."""
    
    serializer_class = TechnicianProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsTechnician, IsOwner]
    
    def get_object(self):
        return self.request.user.technician_profile


class VerificationRequestView(generics.CreateAPIView):
    """Create verification request view."""
    
    serializer_class = VerificationRequestSerializer
    permission_classes = [permissions.IsAuthenticated, IsTechnician]
    
    def create(self, request, *args, **kwargs):
        # Check if technician already has a verification request
        if hasattr(request.user.technician_profile, 'verification_request'):
            return Response(
                {'detail': _('Verification request already exists.')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(technician_profile=request.user.technician_profile)
        
        return Response(
            {'detail': _('Verification request submitted successfully.')},
            status=status.HTTP_201_CREATED
        )


class VerificationRequestStatusView(generics.RetrieveAPIView):
    """Get verification request status."""
    
    serializer_class = VerificationRequestSerializer
    permission_classes = [permissions.IsAuthenticated, IsTechnician]
    
    def get_object(self):
        return get_object_or_404(
            VerificationRequest,
            technician_profile=self.request.user.technician_profile
        )


class VerificationDocumentView(generics.CreateAPIView):
    """Upload verification document view."""
    
    serializer_class = VerificationDocumentSerializer
    permission_classes = [permissions.IsAuthenticated, IsTechnician]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(technician_profile=request.user.technician_profile)
        
        return Response(
            {'detail': _('Document uploaded successfully.')},
            status=status.HTTP_201_CREATED
        )


class VerificationDocumentListView(generics.ListAPIView):
    """List verification documents."""
    
    serializer_class = VerificationDocumentSerializer
    permission_classes = [permissions.IsAuthenticated, IsTechnician]
    
    def get_queryset(self):
        return VerificationDocument.objects.filter(
            technician_profile=self.request.user.technician_profile
        )


class AdminVerificationRequestListView(generics.ListAPIView):
    """Admin list of verification requests."""
    
    serializer_class = AdminVerificationRequestSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        status_filter = self.request.query_params.get('status')
        if status_filter:
            return VerificationRequest.objects.filter(status=status_filter)
        return VerificationRequest.objects.all()


class AdminVerificationRequestDetailView(generics.RetrieveUpdateAPIView):
    """Admin verification request detail view."""
    
    serializer_class = AdminVerificationRequestSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = VerificationRequest.objects.all()
    
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(serializer.data)


class TechnicianSkillView(generics.CreateAPIView):
    """Add skill to technician profile."""
    
    serializer_class = TechnicianSkillSerializer
    permission_classes = [permissions.IsAuthenticated, IsTechnician]
    
    def create(self, request, *args, **kwargs):
        # Check if skill already exists
        skill_id = request.data.get('skill')
        if TechnicianSkill.objects.filter(
            technician_profile=request.user.technician_profile,
            skill_id=skill_id
        ).exists():
            return Response(
                {'detail': _('Skill already added.')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(technician_profile=request.user.technician_profile)
        
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )


class TechnicianSkillListView(generics.ListAPIView):
    """List technician skills."""
    
    serializer_class = TechnicianSkillSerializer
    permission_classes = [permissions.IsAuthenticated, IsTechnician]
    
    def get_queryset(self):
        return TechnicianSkill.objects.filter(
            technician_profile=self.request.user.technician_profile
        )


class PasswordChangeView(generics.UpdateAPIView):
    """Change password view."""
    
    serializer_class = PasswordChangeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(
            {'detail': _('Password changed successfully.')},
            status=status.HTTP_200_OK
        )


class PasswordResetRequestView(generics.CreateAPIView):
    """Password reset request view."""
    
    serializer_class = PasswordResetRequestSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        user = CustomUser.objects.get(email=email)
        
        # Generate reset token
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        
        # Send reset email
        self.send_reset_email(user, token, uid)
        
        return Response(
            {'detail': _('Password reset email sent.')},
            status=status.HTTP_200_OK
        )
    
    def send_reset_email(self, user, token, uid):
        """Send password reset email."""
        subject = _('Password Reset Request')
        reset_url = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}/"
        message = render_to_string('accounts/password_reset_email.html', {
            'user': user,
            'reset_url': reset_url,
        })
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])


class PasswordResetConfirmView(generics.CreateAPIView):
    """Password reset confirmation view."""
    
    serializer_class = PasswordResetConfirmSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            uid = force_str(urlsafe_base64_decode(kwargs['uidb64']))
            user = CustomUser.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, CustomUser.DoesNotExist):
            return Response(
                {'detail': _('Invalid reset link.')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not default_token_generator.check_token(user, kwargs['token']):
            return Response(
                {'detail': _('Invalid reset link.')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Set new password
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return Response(
            {'detail': _('Password reset successfully.')},
            status=status.HTTP_200_OK
        )


# API Views for URL routing
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def me(request):
    """Get current user information."""
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@api_view(['GET'])
def health_check(request):
    """Health check endpoint."""
    return Response({'status': 'ok', 'message': 'Service is healthy'})


# URL patterns will be defined in urls.py