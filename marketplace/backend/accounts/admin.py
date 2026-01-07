"""
Admin configuration for accounts app.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from .models import (
    CustomUser, CustomerProfile, TechnicianProfile,
    VerificationDocument, VerificationRequest, Skill, TechnicianSkill
)


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Custom user admin configuration."""
    
    list_display = [
        'email', 'username', 'first_name', 'last_name',
        'user_type', 'is_verified', 'is_staff', 'is_active'
    ]
    list_filter = ['user_type', 'is_verified', 'is_staff', 'is_active', 'date_joined']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering = ['-date_joined']
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {
            'fields': ('username', 'first_name', 'last_name', 'phone_number')
        }),
        (_('User type'), {'fields': ('user_type', 'is_verified')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ['date_joined', 'last_login']


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    """Customer profile admin configuration."""
    
    list_display = [
        'user', 'company_name', 'registration_number',
        'is_company_approved', 'created_at'
    ]
    list_filter = ['is_company_approved', 'created_at']
    search_fields = ['user__email', 'company_name', 'registration_number']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (None, {'fields': ('user',)}),
        (_('Company Info'), {
            'fields': ('company_name', 'registration_number', 'address')
        }),
        (_('Status'), {'fields': ('is_company_approved',)}),
        (_('Timestamps'), {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(TechnicianProfile)
class TechnicianProfileAdmin(admin.ModelAdmin):
    """Technician profile admin configuration."""
    
    list_display = [
        'user', 'experience_years', 'hourly_rate',
        'verification_status', 'rating', 'successful_services', 'created_at'
    ]
    list_filter = ['verification_status', 'experience_years', 'created_at']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['created_at', 'updated_at', 'verified_at']
    
    fieldsets = (
        (None, {'fields': ('user',)}),
        (_('Profile Info'), {
            'fields': ('bio', 'experience_years', 'hourly_rate')
        }),
        (_('Verification'), {
            'fields': (
                'verification_status', 'verified_at', 'verified_by',
                'verification_score'
            )
        }),
        (_('Performance'), {
            'fields': ('rating', 'total_reviews', 'successful_services')
        }),
        (_('Timestamps'), {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(VerificationDocument)
class VerificationDocumentAdmin(admin.ModelAdmin):
    """Verification document admin configuration."""
    
    list_display = [
        'technician_profile', 'document_type', 'is_authentic',
        'expiration_date', 'uploaded_at'
    ]
    list_filter = ['document_type', 'is_authentic', 'uploaded_at']
    search_fields = [
        'technician_profile__user__email',
        'technician_profile__user__first_name',
        'technician_profile__user__last_name'
    ]
    readonly_fields = ['file_hash', 'uploaded_at']
    
    fieldsets = (
        (None, {
            'fields': ('technician_profile', 'document_type')
        }),
        (_('File'), {
            'fields': ('file', 'file_hash', 'description')
        }),
        (_('Validity'), {
            'fields': ('expiration_date', 'is_authentic')
        }),
        (_('Timestamps'), {'fields': ('uploaded_at',)}),
    )


@admin.register(VerificationRequest)
class VerificationRequestAdmin(admin.ModelAdmin):
    """Verification request admin configuration."""
    
    list_display = [
        'technician_profile', 'status', 'reviewed_by',
        'reviewed_at', 'created_at'
    ]
    list_filter = ['status', 'created_at']
    search_fields = [
        'technician_profile__user__email',
        'technician_profile__user__first_name',
        'technician_profile__user__last_name'
    ]
    readonly_fields = ['reviewed_at', 'created_at', 'updated_at']
    
    fieldsets = (
        (None, {
            'fields': ('technician_profile', 'status')
        }),
        (_('Notes'), {
            'fields': ('notes', 'admin_notes')
        }),
        (_('Review'), {
            'fields': ('reviewed_by', 'reviewed_at')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    actions = ['approve_requests', 'reject_requests']
    
    def approve_requests(self, request, queryset):
        """Approve selected verification requests."""
        for verification_request in queryset.filter(status='pending'):
            verification_request.approve(request.user)
        self.message_user(request, _('Selected requests have been approved.'))
    approve_requests.short_description = _('Approve selected requests')
    
    def reject_requests(self, request, queryset):
        """Reject selected verification requests."""
        for verification_request in queryset.filter(status='pending'):
            verification_request.reject(request.user)
        self.message_user(request, _('Selected requests have been rejected.'))
    reject_requests.short_description = _('Reject selected requests')


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    """Skill admin configuration."""
    
    list_display = ['name', 'category', 'is_active', 'created_at']
    list_filter = ['is_active', 'category', 'created_at']
    search_fields = ['name', 'description']
    
    fieldsets = (
        (None, {
            'fields': ('category', 'icon', 'is_active')
        }),
        (_('Translations'), {
            'fields': ('name', 'description')
        }),
    )


@admin.register(TechnicianSkill)
class TechnicianSkillAdmin(admin.ModelAdmin):
    """Technician skill admin configuration."""
    
    list_display = [
        'technician_profile', 'skill', 'proficiency_level',
        'years_experience', 'certified', 'created_at'
    ]
    list_filter = ['proficiency_level', 'certified', 'created_at']
    search_fields = [
        'technician_profile__user__email',
        'technician_profile__user__first_name',
        'technician_profile__user__last_name',
        'skill__name'
    ]
    readonly_fields = ['created_at']
    
    fieldsets = (
        (None, {
            'fields': ('technician_profile', 'skill')
        }),
        (_('Proficiency'), {
            'fields': ('proficiency_level', 'years_experience', 'certified')
        }),
        (_('Timestamps'), {
            'fields': ('created_at',)
        }),
    )