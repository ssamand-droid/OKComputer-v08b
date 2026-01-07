"""
Service models for the marketplace.

This module contains all models related to service marketplace functionality
including categories, brands, service requests, bids, and reviews.
"""

import os
from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator, MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields
from utils.validators import validate_file_size


def service_request_directory_path(instance, filename):
    """Upload path for service request attachments."""
    return f'service_requests/{instance.customer.user.id}/{filename}'


def bid_attachment_directory_path(instance, filename):
    """Upload path for bid attachments."""
    return f'bids/{instance.technician.user.id}/{filename}'


class Category(TranslatableModel):
    """Service category model."""
    
    translations = TranslatedFields(
        name=models.CharField(_('name'), max_length=100),
        description=models.TextField(_('description'), blank=True),
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        related_name='children',
        null=True,
        blank=True
    )
    icon = models.CharField(_('icon'), max_length=50, blank=True)
    image = models.ImageField(
        _('image'),
        upload_to='categories/',
        blank=True,
        null=True,
        validators=[validate_file_size]
    )
    is_active = models.BooleanField(_('active'), default=True)
    order = models.PositiveIntegerField(_('order'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')
        ordering = ['order', 'translations__name']
    
    def __str__(self):
        return self.name
    
    @property
    def is_parent(self):
        return self.parent is None


class Brand(TranslatableModel):
    """Brand model for devices/equipment."""
    
    translations = TranslatedFields(
        name=models.CharField(_('name'), max_length=100),
        description=models.TextField(_('description'), blank=True),
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='brands'
    )
    logo = models.ImageField(
        _('logo'),
        upload_to='brands/',
        blank=True,
        null=True,
        validators=[validate_file_size]
    )
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Brand')
        verbose_name_plural = _('Brands')
        ordering = ['translations__name']
    
    def __str__(self):
        return self.name


class DeviceModel(TranslatableModel):
    """Device model for specific equipment."""
    
    translations = TranslatedFields(
        name=models.CharField(_('name'), max_length=100),
        description=models.TextField(_('description'), blank=True),
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.CASCADE,
        related_name='models'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='device_models'
    )
    specifications = models.JSONField(_('specifications'), default=dict, blank=True)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Device Model')
        verbose_name_plural = _('Device Models')
        ordering = ['brand', 'translations__name']
    
    def __str__(self):
        return f"{self.brand.name} {self.name}"


class ServiceRequest(models.Model):
    """Service request model."""
    
    class Status(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        PUBLISHED = 'published', _('Published')
        ASSIGNED = 'assigned', _('Assigned')
        IN_PROGRESS = 'in_progress', _('In Progress')
        COMPLETED = 'completed', _('Completed')
        CANCELLED = 'cancelled', _('Cancelled')
        DISPUTED = 'disputed', _('Disputed')
    
    class Priority(models.TextChoices):
        LOW = 'low', _('Low')
        MEDIUM = 'medium', _('Medium')
        HIGH = 'high', _('High')
        URGENT = 'urgent', _('Urgent')
    
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='service_requests'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='service_requests'
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.CASCADE,
        related_name='service_requests',
        null=True,
        blank=True
    )
    device_model = models.ForeignKey(
        DeviceModel,
        on_delete=models.CASCADE,
        related_name='service_requests',
        null=True,
        blank=True
    )
    title = models.CharField(_('title'), max_length=255)
    description = models.TextField(_('description'))
    location = models.CharField(_('location'), max_length=255)
    budget = models.DecimalField(
        _('budget'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    deadline = models.DateTimeField(_('deadline'), null=True, blank=True)
    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )
    attachments = models.ManyToManyField(
        'ServiceRequestAttachment',
        blank=True,
        related_name='service_requests'
    )
    tags = models.JSONField(_('tags'), default=list, blank=True)
    additional_info = models.JSONField(_('additional information'), default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(_('published at'), null=True, blank=True)
    
    class Meta:
        verbose_name = _('Service Request')
        verbose_name_plural = _('Service Requests')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.customer.email}"
    
    @property
    def bid_count(self):
        return self.bids.count()
    
    @property
    def accepted_bid(self):
        return self.bids.filter(status=Bid.Status.ACCEPTED).first()


class ServiceRequestAttachment(models.Model):
    """Service request attachment model."""
    
    file = models.FileField(
        _('file'),
        upload_to=service_request_directory_path,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png', 'pdf', 'doc', 'docx']
            ),
            validate_file_size
        ]
    )
    description = models.CharField(_('description'), max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Service Request Attachment')
        verbose_name_plural = _('Service Request Attachments')
    
    def __str__(self):
        return f"Attachment - {self.file.name}"


class Bid(models.Model):
    """Bid model for service requests."""
    
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        ACCEPTED = 'accepted', _('Accepted')
        REJECTED = 'rejected', _('Rejected')
        CANCELLED = 'cancelled', _('Cancelled')
        WITHDRAWN = 'withdrawn', _('Withdrawn')
    
    service_request = models.ForeignKey(
        ServiceRequest,
        on_delete=models.CASCADE,
        related_name='bids'
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bids'
    )
    price = models.DecimalField(
        _('price'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    timeline = models.PositiveIntegerField(
        _('timeline (days)'),
        validators=[MinValueValidator(1)]
    )
    message = models.TextField(_('message'))
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    attachments = models.ManyToManyField(
        'BidAttachment',
        blank=True,
        related_name='bids'
    )
    is_winner = models.BooleanField(_('is winner'), default=False)
    accepted_at = models.DateTimeField(_('accepted at'), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Bid')
        verbose_name_plural = _('Bids')
        ordering = ['-created_at']
        unique_together = ['service_request', 'technician']
    
    def __str__(self):
        return f"Bid - {self.technician.email} - {self.service_request.title}"
    
    def accept(self):
        """Accept this bid."""
        self.status = self.Status.ACCEPTED
        self.is_winner = True
        self.accepted_at = models.DateTimeField(auto_now=True).value_from_object(self)
        self.save()
        
        # Reject all other bids
        self.service_request.bids.exclude(id=self.id).update(
            status=self.Status.REJECTED
        )
        
        # Update service request status
        self.service_request.status = ServiceRequest.Status.ASSIGNED
        self.service_request.save()


class BidAttachment(models.Model):
    """Bid attachment model."""
    
    file = models.FileField(
        _('file'),
        upload_to=bid_attachment_directory_path,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png', 'pdf', 'doc', 'docx']
            ),
            validate_file_size
        ]
    )
    description = models.CharField(_('description'), max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Bid Attachment')
        verbose_name_plural = _('Bid Attachments')
    
    def __str__(self):
        return f"Bid Attachment - {self.file.name}"


class Review(models.Model):
    """Review model for completed services."""
    
    class Rating(models.IntegerChoices):
        ONE = 1, _('1 - Terrible')
        TWO = 2, _('2 - Bad')
        THREE = 3, _('3 - Average')
        FOUR = 4, _('4 - Good')
        FIVE = 5, _('5 - Excellent')
    
    service_request = models.OneToOneField(
        ServiceRequest,
        on_delete=models.CASCADE,
        related_name='review'
    )
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews_given'
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews_received'
    )
    rating = models.IntegerField(
        _('rating'),
        choices=Rating.choices,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(_('comment'))
    is_anonymous = models.BooleanField(_('anonymous review'), default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Review')
        verbose_name_plural = _('Reviews')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Review - {self.technician.email} - {self.rating}/5"
    
    def save(self, *args, **kwargs):
        # Update technician rating
        super().save(*args, **kwargs)
        self.update_technician_rating()
    
    def update_technician_rating(self):
        """Update technician's average rating."""
        from django.db.models import Avg
        
        technician_profile = self.technician.technician_profile
        reviews = Review.objects.filter(technician=self.technician)
        
        technician_profile.rating = reviews.aggregate(
            avg_rating=Avg('rating')
        )['avg_rating'] or 0.00
        technician_profile.total_reviews = reviews.count()
        technician_profile.save()


class FavoriteTechnician(models.Model):
    """Favorite technician model for customers."""
    
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorite_technicians'
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorited_by'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Favorite Technician')
        verbose_name_plural = _('Favorite Technicians')
        unique_together = ['customer', 'technician']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.customer.email} favorites {self.technician.email}"


class ServiceRequestView(models.Model):
    """Service request view tracking model."""
    
    service_request = models.ForeignKey(
        ServiceRequest,
        on_delete=models.CASCADE,
        related_name='views'
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='service_request_views'
    )
    viewed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Service Request View')
        verbose_name_plural = _('Service Request Views')
        unique_together = ['service_request', 'technician']
        ordering = ['-viewed_at']
    
    def __str__(self):
        return f"{self.technician.email} viewed {self.service_request.title}"