"""
Notification models for the marketplace.

This module contains all models related to notifications, SMS messaging,
and communication with users through various channels.
"""

import uuid
from django.db import models
from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.utils.translation import gettext_lazy as _


class Notification(models.Model):
    """Notification model for all types of notifications."""
    
    class Type(models.TextChoices):
        SERVICE_REQUEST = 'service_request', _('Service Request')
        BID_SUBMITTED = 'bid_submitted', _('Bid Submitted')
        BID_ACCEPTED = 'bid_accepted', _('Bid Accepted')
        BID_REJECTED = 'bid_rejected', _('Bid Rejected')
        PAYMENT_RECEIVED = 'payment_received', _('Payment Received')
        PAYMENT_SENT = 'payment_sent', _('Payment Sent')
        SERVICE_COMPLETED = 'service_completed', _('Service Completed')
        REVIEW_RECEIVED = 'review_received', _('Review Received')
        VERIFICATION_APPROVED = 'verification_approved', _('Verification Approved')
        VERIFICATION_REJECTED = 'verification_rejected', _('Verification Rejected')
        MESSAGE_RECEIVED = 'message_received', _('Message Received')
        SYSTEM = 'system', _('System Notification')
        PROMOTIONAL = 'promotional', _('Promotional')
    
    class Channel(models.TextChoices):
        IN_APP = 'in_app', _('In-App')
        EMAIL = 'email', _('Email')
        SMS = 'sms', _('SMS')
        PUSH = 'push', _('Push Notification')
        WEBHOOK = 'webhook', _('Webhook')
    
    class Priority(models.TextChoices):
        LOW = 'low', _('Low')
        MEDIUM = 'medium', _('Medium')
        HIGH = 'high', _('High')
        URGENT = 'urgent', _('Urgent')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    type = models.CharField(
        max_length=50,
        choices=Type.choices
    )
    channel = models.CharField(
        max_length=20,
        choices=Channel.choices,
        default=Channel.IN_APP
    )
    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )
    title = models.CharField(_('title'), max_length=255)
    message = models.TextField(_('message'))
    data = models.JSONField(_('additional data'), default=dict, blank=True)
    
    # Generic foreign key for related objects
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    object_id = models.CharField(max_length=255, null=True, blank=True)
    related_object = GenericForeignKey('content_type', 'object_id')
    
    # Delivery tracking
    is_read = models.BooleanField(_('read'), default=False)
    read_at = models.DateTimeField(_('read at'), null=True, blank=True)
    is_sent = models.BooleanField(_('sent'), default=False)
    sent_at = models.DateTimeField(_('sent at'), null=True, blank=True)
    delivery_status = models.CharField(
        _('delivery status'),
        max_length=50,
        blank=True
    )
    
    # Scheduling
    scheduled_for = models.DateTimeField(_('scheduled for'), null=True, blank=True)
    expires_at = models.DateTimeField(_('expires at'), null=True, blank=True)
    
    # Metadata
    metadata = models.JSONField(_('metadata'), default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Notification')
        verbose_name_plural = _('Notifications')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read', 'created_at']),
            models.Index(fields=['type', 'channel', 'priority']),
        ]
    
    def __str__(self):
        return f"{self.get_type_display()} - {self.recipient.email}"
    
    def mark_as_read(self):
        """Mark notification as read."""
        self.is_read = True
        self.read_at = models.DateTimeField(auto_now=True).value_from_object(self)
        self.save()
    
    def mark_as_sent(self, delivery_status=''):
        """Mark notification as sent."""
        self.is_sent = True
        self.sent_at = models.DateTimeField(auto_now=True).value_from_object(self)
        self.delivery_status = delivery_status
        self.save()
    
    def is_expired(self):
        """Check if notification has expired."""
        if self.expires_at:
            from django.utils import timezone
            return timezone.now() > self.expires_at
        return False
    
    def send(self):
        """Send notification through appropriate channel."""
        from .services import NotificationService
        
        service = NotificationService()
        return service.send_notification(self)


class SMSMessage(models.Model):
    """SMS message model for KavehNegar integration."""
    
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        SENT = 'sent', _('Sent')
        DELIVERED = 'delivered', _('Delivered')
        FAILED = 'failed', _('Failed')
        CANCELLED = 'cancelled', _('Cancelled')
    
    class Type(models.TextChoices):
        OTP = 'otp', _('OTP')
        TRANSACTIONAL = 'transactional', _('Transactional')
        PROMOTIONAL = 'promotional', _('Promotional')
        VERIFICATION = 'verification', _('Verification')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sms_messages',
        null=True,
        blank=True
    )
    phone_number = models.CharField(_('phone number'), max_length=20)
    message = models.TextField(_('message'))
    type = models.CharField(
        max_length=20,
        choices=Type.choices,
        default=Type.TRANSACTIONAL
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    message_id = models.CharField(
        _('message ID'),
        max_length=255,
        blank=True
    )
    sender_number = models.CharField(
        _('sender number'),
        max_length=20,
        blank=True
    )
    cost = models.DecimalField(
        _('cost'),
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    delivery_status = models.CharField(
        _('delivery status'),
        max_length=50,
        blank=True
    )
    delivery_time = models.DateTimeField(_('delivery time'), null=True, blank=True)
    error_message = models.TextField(_('error message'), blank=True)
    retry_count = models.PositiveIntegerField(_('retry count'), default=0)
    max_retries = models.PositiveIntegerField(_('max retries'), default=3)
    scheduled_for = models.DateTimeField(_('scheduled for'), null=True, blank=True)
    expires_at = models.DateTimeField(_('expires at'), null=True, blank=True)
    
    # Metadata
    metadata = models.JSONField(_('metadata'), default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('SMS Message')
        verbose_name_plural = _('SMS Messages')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['phone_number', 'status', 'created_at']),
            models.Index(fields=['message_id', 'status']),
        ]
    
    def __str__(self):
        return f"SMS to {self.phone_number} - {self.get_status_display()}"
    
    def mark_as_sent(self, message_id, cost=0.00):
        """Mark SMS as sent."""
        self.status = self.Status.SENT
        self.message_id = message_id
        self.cost = cost
        self.save()
    
    def mark_as_delivered(self):
        """Mark SMS as delivered."""
        self.status = self.Status.DELIVERED
        self.delivery_time = models.DateTimeField(auto_now=True).value_from_object(self)
        self.save()
    
    def mark_as_failed(self, error_message=''):
        """Mark SMS as failed."""
        self.status = self.Status.FAILED
        self.error_message = error_message
        self.retry_count += 1
        self.save()
    
    def can_retry(self):
        """Check if SMS can be retried."""
        return (
            self.status == self.Status.FAILED and
            self.retry_count < self.max_retries and
            not self.is_expired()
        )
    
    def is_expired(self):
        """Check if SMS has expired."""
        if self.expires_at:
            from django.utils import timezone
            return timezone.now() > self.expires_at
        return False


class EmailMessage(models.Model):
    """Email message model."""
    
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        SENT = 'sent', _('Sent')
        DELIVERED = 'delivered', _('Delivered')
        FAILED = 'failed', _('Failed')
        BOUNCED = 'bounced', _('Bounced')
        COMPLAINED = 'complained', _('Complained')
    
    class Priority(models.TextChoices):
        LOW = 'low', _('Low')
        NORMAL = 'normal', _('Normal')
        HIGH = 'high', _('High')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='email_messages',
        null=True,
        blank=True
    )
    to_email = models.EmailField(_('to email'))
    from_email = models.EmailField(_('from email'))
    subject = models.CharField(_('subject'), max_length=255)
    body = models.TextField(_('body'))
    html_body = models.TextField(_('HTML body'), blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.NORMAL
    )
    message_id = models.CharField(
        _('message ID'),
        max_length=255,
        blank=True
    )
    error_message = models.TextField(_('error message'), blank=True)
    bounce_reason = models.CharField(_('bounce reason'), max_length=255, blank=True)
    complaint_type = models.CharField(_('complaint type'), max_length=50, blank=True)
    retry_count = models.PositiveIntegerField(_('retry count'), default=0)
    max_retries = models.PositiveIntegerField(_('max retries'), default=3)
    scheduled_for = models.DateTimeField(_('scheduled for'), null=True, blank=True)
    
    # Metadata
    metadata = models.JSONField(_('metadata'), default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Email Message')
        verbose_name_plural = _('Email Messages')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Email to {self.to_email} - {self.get_status_display()}"
    
    def mark_as_sent(self, message_id=''):
        """Mark email as sent."""
        self.status = self.Status.SENT
        self.message_id = message_id
        self.save()
    
    def mark_as_delivered(self):
        """Mark email as delivered."""
        self.status = self.Status.DELIVERED
        self.save()
    
    def mark_as_failed(self, error_message=''):
        """Mark email as failed."""
        self.status = self.Status.FAILED
        self.error_message = error_message
        self.retry_count += 1
        self.save()
    
    def mark_as_bounced(self, reason=''):
        """Mark email as bounced."""
        self.status = self.Status.BOUNCED
        self.bounce_reason = reason
        self.save()
    
    def mark_as_complained(self, complaint_type=''):
        """Mark email as complained."""
        self.status = self.Status.COMPLAINED
        self.complaint_type = complaint_type
        self.save()


class NotificationTemplate(models.Model):
    """Notification template model for reusable notifications."""
    
    class Channel(models.TextChoices):
        IN_APP = 'in_app', _('In-App')
        EMAIL = 'email', _('Email')
        SMS = 'sms', _('SMS')
        PUSH = 'push', _('Push Notification')
    
    name = models.CharField(_('name'), max_length=100, unique=True)
    channel = models.CharField(
        max_length=20,
        choices=Channel.choices
    )
    subject = models.CharField(_('subject'), max_length=255, blank=True)
    title = models.CharField(_('title'), max_length=255, blank=True)
    content = models.TextField(_('content'))
    html_content = models.TextField(_('HTML content'), blank=True)
    variables = models.JSONField(
        _('variables'),
        default=list,
        help_text=_('List of available variables for template')
    )
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Notification Template')
        verbose_name_plural = _('Notification Templates')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.get_channel_display()})"
    
    def render_content(self, context):
        """Render template content with context."""
        from django.template import Template, Context
        
        template = Template(self.content)
        return template.render(Context(context))


class NotificationPreference(models.Model):
    """Notification preference model for user settings."""
    
    class Channel(models.TextChoices):
        IN_APP = 'in_app', _('In-App')
        EMAIL = 'email', _('Email')
        SMS = 'sms', _('SMS')
        PUSH = 'push', _('Push Notification')
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notification_preferences'
    )
    notification_type = models.CharField(
        _('notification type'),
        max_length=50,
        choices=Notification.Type.choices
    )
    channel = models.CharField(
        max_length=20,
        choices=Channel.choices
    )
    is_enabled = models.BooleanField(_('enabled'), default=True)
    
    # Timing preferences
    quiet_hours_start = models.TimeField(_('quiet hours start'), null=True, blank=True)
    quiet_hours_end = models.TimeField(_('quiet hours end'), null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Notification Preference')
        verbose_name_plural = _('Notification Preferences')
        unique_together = ['user', 'notification_type', 'channel']
    
    def __str__(self):
        return f"{self.user.email} - {self.notification_type} ({self.channel})"
    
    def is_allowed_now(self):
        """Check if notification is allowed at current time."""
        if not self.quiet_hours_start or not self.quiet_hours_end:
            return True
        
        from django.utils import timezone
        current_time = timezone.now().time()
        
        if self.quiet_hours_start <= self.quiet_hours_end:
            # Quiet hours don't cross midnight
            return not (self.quiet_hours_start <= current_time <= self.quiet_hours_end)
        else:
            # Quiet hours cross midnight
            return not (
                current_time >= self.quiet_hours_start or
                current_time <= self.quiet_hours_end
            )