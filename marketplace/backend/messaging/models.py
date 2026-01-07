"""
Messaging models for the marketplace.

This module contains all models related to internal messaging system
including conversations, messages, and real-time communication features.
"""

import uuid
from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey


class Conversation(models.Model):
    """Conversation model for messaging between users."""
    
    class Type(models.TextChoices):
        DIRECT = 'direct', _('Direct Message')
        SERVICE = 'service', _('Service Related')
        SUPPORT = 'support', _('Support')
        GROUP = 'group', _('Group Chat')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    type = models.CharField(
        max_length=20,
        choices=Type.choices,
        default=Type.DIRECT
    )
    subject = models.CharField(_('subject'), max_length=255, blank=True)
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='ConversationParticipant',
        related_name='conversations'
    )
    
    # Generic foreign key for service-related conversations
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    object_id = models.CharField(max_length=255, null=True, blank=True)
    related_object = GenericForeignKey('content_type', 'object_id')
    
    # Metadata
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_message_at = models.DateTimeField(_('last message at'), null=True, blank=True)
    
    class Meta:
        verbose_name = _('Conversation')
        verbose_name_plural = _('Conversations')
        ordering = ['-last_message_at', '-updated_at']
    
    def __str__(self):
        if self.subject:
            return f"{self.get_type_display()}: {self.subject}"
        return f"{self.get_type_display()} - {self.id}"
    
    @property
    def participant_count(self):
        return self.participants.count()
    
    @property
    def message_count(self):
        return self.messages.count()
    
    @property
    def latest_message(self):
        return self.messages.order_by('-created_at').first()
    
    def add_participant(self, user):
        """Add participant to conversation."""
        if not self.participants.filter(id=user.id).exists():
            ConversationParticipant.objects.create(
                conversation=self,
                user=user
            )
    
    def remove_participant(self, user):
        """Remove participant from conversation."""
        ConversationParticipant.objects.filter(
            conversation=self,
            user=user
        ).delete()
    
    def mark_as_read(self, user):
        """Mark conversation as read for user."""
        participant = self.participants.through.objects.filter(
            conversation=self,
            user=user
        ).first()
        if participant:
            participant.last_read_at = models.DateTimeField(auto_now=True).value_from_object(participant)
            participant.save()
    
    def get_unread_count(self, user):
        """Get unread message count for user."""
        participant = self.participants.through.objects.filter(
            conversation=self,
            user=user
        ).first()
        
        if not participant or not participant.last_read_at:
            return self.message_count
        
        return self.messages.filter(
            created_at__gt=participant.last_read_at
        ).count()


class ConversationParticipant(models.Model):
    """Through model for conversation participants."""
    
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='conversation_participants'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conversation_participations'
    )
    joined_at = models.DateTimeField(auto_now_add=True)
    last_read_at = models.DateTimeField(_('last read at'), null=True, blank=True)
    is_muted = models.BooleanField(_('muted'), default=False)
    
    class Meta:
        verbose_name = _('Conversation Participant')
        verbose_name_plural = _('Conversation Participants')
        unique_together = ['conversation', 'user']
    
    def __str__(self):
        return f"{self.user.email} in {self.conversation}"


class Message(models.Model):
    """Message model for conversations."""
    
    class Type(models.TextChoices):
        TEXT = 'text', _('Text')
        IMAGE = 'image', _('Image')
        FILE = 'file', _('File')
        SYSTEM = 'system', _('System Message')
        CALL = 'call', _('Call')
        VIDEO_CALL = 'video_call', _('Video Call')
    
    class Status(models.TextChoices):
        SENDING = 'sending', _('Sending')
        SENT = 'sent', _('Sent')
        DELIVERED = 'delivered', _('Delivered')
        READ = 'read', _('Read')
        FAILED = 'failed', _('Failed')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )
    type = models.CharField(
        max_length=20,
        choices=Type.choices,
        default=Type.TEXT
    )
    content = models.TextField(_('content'))
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SENDING
    )
    parent_message = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        related_name='replies',
        null=True,
        blank=True
    )
    is_edited = models.BooleanField(_('edited'), default=False)
    edited_at = models.DateTimeField(_('edited at'), null=True, blank=True)
    
    # Delivery tracking
    delivered_to = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='MessageDelivery',
        related_name='delivered_messages'
    )
    read_by = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='MessageRead',
        related_name='read_messages'
    )
    
    # Metadata
    metadata = models.JSONField(_('metadata'), default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Message')
        verbose_name_plural = _('Messages')
        ordering = ['created_at']
    
    def __str__(self):
        return f"Message {self.id} - {self.sender.email}"
    
    def mark_as_sent(self):
        """Mark message as sent."""
        self.status = self.Status.SENT
        self.save()
    
    def mark_as_delivered(self, user):
        """Mark message as delivered to user."""
        MessageDelivery.objects.get_or_create(
            message=self,
            user=user
        )
        
        # Update message status if all participants received it
        total_participants = self.conversation.participants.count()
        delivered_count = self.delivered_to.count()
        
        if delivered_count >= total_participants - 1:  # Exclude sender
            self.status = self.Status.DELIVERED
            self.save()
    
    def mark_as_read(self, user):
        """Mark message as read by user."""
        MessageRead.objects.get_or_create(
            message=self,
            user=user
        )
        
        # Update message status if all participants read it
        total_participants = self.conversation.participants.count()
        read_count = self.read_by.count()
        
        if read_count >= total_participants - 1:  # Exclude sender
            self.status = self.Status.READ
            self.save()
    
    def edit(self, new_content):
        """Edit message content."""
        self.content = new_content
        self.is_edited = True
        self.edited_at = models.DateTimeField(auto_now=True).value_from_object(self)
        self.save()


class MessageDelivery(models.Model):
    """Through model for message delivery tracking."""
    
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='message_deliveries'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='message_deliveries'
    )
    delivered_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Message Delivery')
        verbose_name_plural = _('Message Deliveries')
        unique_together = ['message', 'user']


class MessageRead(models.Model):
    """Through model for message read tracking."""
    
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='message_reads'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='message_reads'
    )
    read_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Message Read')
        verbose_name_plural = _('Message Reads')
        unique_together = ['message', 'user']


class MessageAttachment(models.Model):
    """Message attachment model."""
    
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='attachments'
    )
    file = models.FileField(
        _('file'),
        upload_to='message_attachments/%Y/%m/%d/'
    )
    filename = models.CharField(_('filename'), max_length=255)
    file_size = models.PositiveIntegerField(_('file size'))
    content_type = models.CharField(_('content type'), max_length=100)
    thumbnail = models.ImageField(
        _('thumbnail'),
        upload_to='message_thumbnails/%Y/%m/%d/',
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Message Attachment')
        verbose_name_plural = _('Message Attachments')
    
    def __str__(self):
        return f"Attachment - {self.filename}"


class TypingIndicator(models.Model):
    """Typing indicator model for real-time typing status."""
    
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='typing_indicators'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='typing_indicators'
    )
    is_typing = models.BooleanField(_('is typing'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Typing Indicator')
        verbose_name_plural = _('Typing Indicators')
        unique_together = ['conversation', 'user']
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.user.email} typing in {self.conversation}"


class MessageReaction(models.Model):
    """Message reaction model for emoji reactions."""
    
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='reactions'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='message_reactions'
    )
    emoji = models.CharField(_('emoji'), max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Message Reaction')
        verbose_name_plural = _('Message Reactions')
        unique_together = ['message', 'user', 'emoji']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} reacted {self.emoji} to {self.message.id}"


class ConversationSettings(models.Model):
    """Conversation settings model for user preferences."""
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conversation_settings'
    )
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='user_settings'
    )
    is_muted = models.BooleanField(_('muted'), default=False)
    mute_until = models.DateTimeField(_('mute until'), null=True, blank=True)
    notification_enabled = models.BooleanField(_('notifications enabled'), default=True)
    custom_color = models.CharField(_('custom color'), max_length=7, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Conversation Setting')
        verbose_name_plural = _('Conversation Settings')
        unique_together = ['user', 'conversation']
    
    def __str__(self):
        return f"{self.user.email} settings for {self.conversation}"


class MessageSearch(models.Model):
    """Message search index model for full-text search."""
    
    message = models.OneToOneField(
        Message,
        on_delete=models.CASCADE,
        related_name='search_index'
    )
    search_vector = models.TextField(_('search vector'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Message Search Index')
        verbose_name_plural = _('Message Search Indexes')
    
    def __str__(self):
        return f"Search index for message {self.message.id}"


# Signal handlers for automatic updates
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver


@receiver(post_save, sender=Message)
def update_conversation_timestamp(sender, instance, created, **kwargs):
    """Update conversation timestamp when new message is sent."""
    if created:
        instance.conversation.last_message_at = instance.created_at
        instance.conversation.save()


@receiver(post_save, sender=ConversationParticipant)
def update_participant_count(sender, instance, created, **kwargs):
    """Update conversation participant count."""
    if created:
        # Create conversation settings for new participant
        ConversationSettings.objects.get_or_create(
            user=instance.user,
            conversation=instance.conversation
        )


@receiver(post_delete, sender=ConversationParticipant)
def cleanup_conversation_settings(sender, instance, **kwargs):
    """Clean up conversation settings when participant leaves."""
    ConversationSettings.objects.filter(
        user=instance.user,
        conversation=instance.conversation
    ).delete()


@receiver(post_save, sender=Message)
def create_search_index(sender, instance, created, **kwargs):
    """Create search index for new messages."""
    if created and instance.type == Message.Type.TEXT:
        from django.contrib.postgres.search import SearchVector
        
        # Create or update search index
        search_index, _ = MessageSearch.objects.get_or_create(
            message=instance
        )
        
        # Update search vector (in production, use PostgreSQL full-text search)
        search_text = f"{instance.content} {instance.sender.email}"
        search_index.search_vector = search_text
        search_index.save()