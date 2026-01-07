"""
Account serializers for the marketplace.

This module contains all serializers related to user accounts, authentication,
and profile management.
"""

from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.utils.translation import gettext_lazy as _
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from .models import (
    CustomUser, CustomerProfile, TechnicianProfile, 
    VerificationDocument, VerificationRequest, Skill, TechnicianSkill
)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom token serializer to include user data."""
    
    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Add user data to response
        user = self.user
        data['user'] = {
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'user_type': user.user_type,
            'is_verified': user.is_verified,
            'avatar': user.avatar.url if user.avatar else None,
        }
        
        # Add profile data
        if user.is_technician and hasattr(user, 'technician_profile'):
            data['user']['profile'] = {
                'verification_status': user.technician_profile.verification_status,
                'rating': float(user.technician_profile.rating),
                'successful_services': user.technician_profile.successful_services,
            }
        elif user.is_customer and hasattr(user, 'customer_profile'):
            data['user']['profile'] = {
                'company_name': user.customer_profile.company_name,
                'is_company_approved': user.customer_profile.is_company_approved,
            }
        
        return data


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )
    
    class Meta:
        model = CustomUser
        fields = [
            'email', 'username', 'password', 'password_confirm',
            'phone_number', 'user_type', 'first_name', 'last_name'
        ]
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True},
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': _('Password fields do not match.')
            })
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = CustomUser.objects.create_user(**validated_data)
        return user


class UserSerializer(serializers.ModelSerializer):
    """Basic user serializer."""
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'email', 'username', 'first_name', 'last_name',
            'phone_number', 'user_type', 'is_verified', 'avatar',
            'date_joined'
        ]
        read_only_fields = ['id', 'is_verified', 'date_joined']


class CustomerProfileSerializer(serializers.ModelSerializer):
    """Customer profile serializer."""
    
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = CustomerProfile
        fields = [
            'user', 'company_name', 'registration_number',
            'address', 'is_company_approved', 'created_at', 'updated_at'
        ]
        read_only_fields = ['is_company_approved', 'created_at', 'updated_at']


class TechnicianProfileSerializer(serializers.ModelSerializer):
    """Technician profile serializer."""
    
    user = UserSerializer(read_only=True)
    skills = serializers.SerializerMethodField()
    
    class Meta:
        model = TechnicianProfile
        fields = [
            'user', 'bio', 'experience_years', 'hourly_rate',
            'verification_status', 'verified_at', 'verified_by',
            'rating', 'total_reviews', 'successful_services',
            'skills', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'verification_status', 'verified_at', 'verified_by',
            'rating', 'total_reviews', 'successful_services',
            'created_at', 'updated_at'
        ]
    
    def get_skills(self, obj):
        """Get technician skills with proficiency levels."""
        technician_skills = TechnicianSkill.objects.filter(technician_profile=obj)
        return TechnicianSkillSerializer(technician_skills, many=True).data


class SkillSerializer(serializers.ModelSerializer):
    """Skill serializer."""
    
    class Meta:
        model = Skill
        fields = ['id', 'name', 'description', 'category', 'icon', 'is_active']


class TechnicianSkillSerializer(serializers.ModelSerializer):
    """Technician skill serializer."""
    
    skill = SkillSerializer(read_only=True)
    skill_id = serializers.PrimaryKeyRelatedField(
        queryset=Skill.objects.all(),
        source='skill',
        write_only=True
    )
    
    class Meta:
        model = TechnicianSkill
        fields = [
            'skill', 'skill_id', 'proficiency_level',
            'years_experience', 'certified', 'created_at'
        ]
        read_only_fields = ['created_at']


class VerificationDocumentSerializer(serializers.ModelSerializer):
    """Verification document serializer."""
    
    class Meta:
        model = VerificationDocument
        fields = [
            'id', 'technician_profile', 'document_type', 'file',
            'file_hash', 'expiration_date', 'description', 'is_authentic',
            'uploaded_at'
        ]
        read_only_fields = ['file_hash', 'uploaded_at']
    
    def validate_file(self, value):
        """Validate file upload."""
        if value.size > 10 * 1024 * 1024:  # 10MB limit
            raise serializers.ValidationError(
                _('File size cannot exceed 10MB.')
            )
        return value


class VerificationRequestSerializer(serializers.ModelSerializer):
    """Verification request serializer."""
    
    documents = VerificationDocumentSerializer(many=True, read_only=True)
    
    class Meta:
        model = VerificationRequest
        fields = [
            'id', 'technician_profile', 'status', 'notes',
            'admin_notes', 'reviewed_by', 'reviewed_at',
            'documents', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'status', 'admin_notes', 'reviewed_by',
            'reviewed_at', 'created_at', 'updated_at'
        ]


class AdminVerificationRequestSerializer(serializers.ModelSerializer):
    """Admin verification request serializer."""
    
    technician_profile = TechnicianProfileSerializer(read_only=True)
    documents = VerificationDocumentSerializer(many=True, read_only=True)
    
    class Meta:
        model = VerificationRequest
        fields = [
            'id', 'technician_profile', 'status', 'notes',
            'admin_notes', 'reviewed_by', 'reviewed_at',
            'documents', 'created_at', 'updated_at'
        ]
        read_only_fields = ['reviewed_by', 'reviewed_at']
    
    def update(self, instance, validated_data):
        """Update verification request with admin actions."""
        request = self.context.get('request')
        if request and request.user.is_staff:
            if 'status' in validated_data:
                status = validated_data['status']
                if status == VerificationRequest.Status.APPROVED:
                    instance.approve(request.user, validated_data.get('admin_notes', ''))
                elif status == VerificationRequest.Status.REJECTED:
                    instance.reject(request.user, validated_data.get('admin_notes', ''))
        
        return super().update(instance, validated_data)


class PasswordChangeSerializer(serializers.Serializer):
    """Password change serializer."""
    
    old_password = serializers.CharField(required=True, style={'input_type': 'password'})
    new_password = serializers.CharField(
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    new_password_confirm = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({
                'new_password_confirm': _('New password fields do not match.')
            })
        return attrs
    
    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError(_('Old password is incorrect.'))
        return value
    
    def save(self, **kwargs):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    """Password reset request serializer."""
    
    email = serializers.EmailField(required=True)
    
    def validate_email(self, value):
        try:
            CustomUser.objects.get(email=value)
        except CustomUser.DoesNotExist:
            raise serializers.ValidationError(_('User with this email does not exist.'))
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Password reset confirmation serializer."""
    
    token = serializers.CharField(required=True)
    new_password = serializers.CharField(
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    new_password_confirm = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({
                'new_password_confirm': _('Password fields do not match.')
            })
        return attrs