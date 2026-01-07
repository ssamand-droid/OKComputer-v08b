"""
Account models for the marketplace.

This module contains all user-related models including CustomUser, CustomerProfile,
TechnicianProfile, and verification-related models.
"""

import os
import hashlib
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.core.validators import FileExtensionValidator
from django.conf import settings
from parler.models import TranslatableModel, TranslatedFields
from utils.validators import validate_file_size


def get_file_hash(file):
    """Calculate SHA256 hash of a file."""
    hash_sha256 = hashlib.sha256()
    for chunk in file.chunks():
        hash_sha256.update(chunk)
    return hash_sha256.hexdigest()


def user_directory_path(instance, filename):
    """Upload path for user files."""
    return f'users/{instance.user.id}/{filename}'


def verification_document_path(instance, filename):
    """Upload path for verification documents."""
    return f'verification/{instance.technician_profile.user.id}/{filename}'


class CustomUser(AbstractUser):
    """Custom user model with email as username."""
    
    class UserType(models.TextChoices):
        CUSTOMER = 'customer', _('Customer')
        TECHNICIAN = 'technician', _('Technician')
    
    email = models.EmailField(_('email address'), unique=True)
    phone_number = models.CharField(_('phone number'), max_length=20, blank=True)
    user_type = models.CharField(
        max_length=20,
        choices=UserType.choices,
        default=UserType.CUSTOMER
    )
    is_verified = models.BooleanField(_('verified'), default=False)
    verification_score = models.IntegerField(_('verification score'), default=0)
    avatar = models.ImageField(
        _('avatar'),
        upload_to=user_directory_path,
        blank=True,
        null=True,
        validators=[validate_file_size]
    )
    
    # Email should be the username field
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-date_joined']
    
    def __str__(self):
        return self.email
    
    @property
    def is_technician(self):
        return self.user_type == self.UserType.TECHNICIAN
    
    @property
    def is_customer(self):
        return self.user_type == self.UserType.CUSTOMER


class CustomerProfile(models.Model):
    """Customer profile model."""
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='customer_profile'
    )
    company_name = models.CharField(_('company name'), max_length=255, blank=True)
    registration_number = models.CharField(_('registration number'), max_length=50, blank=True)
    address = models.TextField(_('address'), blank=True)
    is_company_approved = models.BooleanField(_('company approved'), default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Customer Profile')
        verbose_name_plural = _('Customer Profiles')
    
    def __str__(self):
        return f"{self.user.email} - Customer"


class TechnicianProfile(models.Model):
    """Technician profile model."""
    
    class VerificationStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='technician_profile'
    )
    bio = models.TextField(_('biography'), blank=True)
    experience_years = models.PositiveIntegerField(_('years of experience'), default=0)
    hourly_rate = models.DecimalField(
        _('hourly rate'),
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING
    )
    verified_at = models.DateTimeField(_('verified at'), null=True, blank=True)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='verified_technicians',
        null=True,
        blank=True
    )
    rating = models.DecimalField(
        _('rating'),
        max_digits=3,
        decimal_places=2,
        default=0.00
    )
    total_reviews = models.PositiveIntegerField(_('total reviews'), default=0)
    successful_services = models.PositiveIntegerField(_('successful services'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Technician Profile')
        verbose_name_plural = _('Technician Profiles')
        ordering = ['-verification_score', '-rating']
    
    def __str__(self):
        return f"{self.user.email} - Technician"
    
    @property
    def is_verified(self):
        return self.verification_status == self.VerificationStatus.APPROVED


class VerificationDocument(models.Model):
    """Verification document model for technicians."""
    
    class DocumentType(models.TextChoices):
        CERTIFICATE = 'certificate', _('Certificate')
        ID_CARD = 'id_card', _('ID Card')
        INTRO_VIDEO = 'intro_video', _('Introduction Video')
        PORTFOLIO = 'portfolio', _('Portfolio')
        OTHER = 'other', _('Other')
    
    technician_profile = models.ForeignKey(
        TechnicianProfile,
        on_delete=models.CASCADE,
        related_name='verification_documents'
    )
    document_type = models.CharField(
        max_length=20,
        choices=DocumentType.choices
    )
    file = models.FileField(
        _('file'),
        upload_to=verification_document_path,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf', 'jpg', 'jpeg', 'png', 'mp4', 'mov', 'avi']
            ),
            validate_file_size
        ]
    )
    file_hash = models.CharField(_('file hash'), max_length=64, blank=True)
    expiration_date = models.DateField(_('expiration date'), null=True, blank=True)
    description = models.TextField(_('description'), blank=True)
    is_authentic = models.BooleanField(_('is authentic'), default=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Verification Document')
        verbose_name_plural = _('Verification Documents')
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.technician_profile.user.email} - {self.get_document_type_display()}"
    
    def save(self, *args, **kwargs):
        if self.file and not self.file_hash:
            self.file_hash = get_file_hash(self.file)
        super().save(*args, **kwargs)


class VerificationRequest(models.Model):
    """Verification request model."""
    
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')
    
    technician_profile = models.OneToOneField(
        TechnicianProfile,
        on_delete=models.CASCADE,
        related_name='verification_request'
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    notes = models.TextField(_('notes'), blank=True)
    admin_notes = models.TextField(_('admin notes'), blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='reviewed_verifications',
        null=True,
        blank=True
    )
    reviewed_at = models.DateTimeField(_('reviewed at'), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Verification Request')
        verbose_name_plural = _('Verification Requests')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.technician_profile.user.email} - {self.get_status_display()}"
    
    def approve(self, admin_user, notes=''):
        """Approve the verification request."""
        self.status = self.Status.APPROVED
        self.reviewed_by = admin_user
        self.reviewed_at = models.DateTimeField(auto_now=True).value_from_object(self)
        self.admin_notes = notes
        self.save()
        
        # Update technician profile
        self.technician_profile.verification_status = TechnicianProfile.VerificationStatus.APPROVED
        self.technician_profile.verified_at = self.reviewed_at
        self.technician_profile.verified_by = admin_user
        self.technician_profile.verification_score += 100
        self.technician_profile.save()
        
        # Update user verification status
        self.technician_profile.user.is_verified = True
        self.technician_profile.user.save()
    
    def reject(self, admin_user, notes=''):
        """Reject the verification request."""
        self.status = self.Status.REJECTED
        self.reviewed_by = admin_user
        self.reviewed_at = models.DateTimeField(auto_now=True).value_from_object(self)
        self.admin_notes = notes
        self.save()
        
        # Update technician profile
        self.technician_profile.verification_status = TechnicianProfile.VerificationStatus.REJECTED
        self.technician_profile.save()


class Skill(models.Model):
    """Skill model for technicians."""
    
    translations = TranslatedFields(
        name=models.CharField(_('name'), max_length=100),
        description=models.TextField(_('description'), blank=True),
    )
    category = models.ForeignKey(
        'services.Category',
        on_delete=models.CASCADE,
        related_name='skills'
    )
    icon = models.CharField(_('icon'), max_length=50, blank=True)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Skill')
        verbose_name_plural = _('Skills')
        ordering = ['translations__name']
    
    def __str__(self):
        return self.name


class TechnicianSkill(models.Model):
    """Many-to-many relationship between technicians and skills."""
    
    technician_profile = models.ForeignKey(
        TechnicianProfile,
        on_delete=models.CASCADE,
        related_name='technician_skills'
    )
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='technician_skills'
    )
    proficiency_level = models.PositiveIntegerField(
        _('proficiency level'),
        choices=[(i, i) for i in range(1, 6)],
        default=3
    )
    years_experience = models.PositiveIntegerField(_('years of experience'), default=0)
    certified = models.BooleanField(_('certified'), default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Technician Skill')
        verbose_name_plural = _('Technician Skills')
        unique_together = ['technician_profile', 'skill']
    
    def __str__(self):
        return f"{self.technician_profile.user.email} - {self.skill.name}"