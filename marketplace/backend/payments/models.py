"""
Payment models for the marketplace.

This module contains all models related to payment processing,
escrow management, transactions, and payouts.
"""

import uuid
from decimal import Decimal
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _
from services.models import ServiceRequest, Bid


class Escrow(models.Model):
    """Escrow model for holding funds during service completion."""
    
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        FUNDED = 'funded', _('Funded')
        IN_PROGRESS = 'in_progress', _('In Progress')
        COMPLETED = 'completed', _('Completed')
        DISPUTED = 'disputed', _('Disputed')
        REFUNDED = 'refunded', _('Refunded')
        RELEASED = 'released', _('Released')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service_request = models.OneToOneField(
        ServiceRequest,
        on_delete=models.CASCADE,
        related_name='escrow'
    )
    bid = models.OneToOneField(
        Bid,
        on_delete=models.CASCADE,
        related_name='escrow'
    )
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='customer_escrows'
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='technician_escrows'
    )
    amount = models.DecimalField(
        _('amount'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    platform_fee = models.DecimalField(
        _('platform fee'),
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    vat_amount = models.DecimalField(
        _('VAT amount'),
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    technician_amount = models.DecimalField(
        _('technician amount'),
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    payment_reference = models.CharField(
        _('payment reference'),
        max_length=255,
        blank=True
    )
    funded_at = models.DateTimeField(_('funded at'), null=True, blank=True)
    completed_at = models.DateTimeField(_('completed at'), null=True, blank=True)
    released_at = models.DateTimeField(_('released at'), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Escrow')
        verbose_name_plural = _('Escrows')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Escrow {self.id} - {self.service_request.title}"
    
    def calculate_fees(self):
        """Calculate platform fee and VAT."""
        # Platform fee: 15%
        self.platform_fee = self.amount * Decimal('0.15')
        
        # VAT: 5% of (amount + platform_fee)
        self.vat_amount = (self.amount + self.platform_fee) * Decimal('0.05')
        
        # Technician amount: amount - platform_fee
        self.technician_amount = self.amount - self.platform_fee
        
        return {
            'platform_fee': self.platform_fee,
            'vat_amount': self.vat_amount,
            'technician_amount': self.technician_amount,
        }
    
    def fund(self, payment_reference):
        """Fund the escrow."""
        self.status = self.Status.FUNDED
        self.payment_reference = payment_reference
        self.funded_at = models.DateTimeField(auto_now=True).value_from_object(self)
        self.calculate_fees()
        self.save()
        
        # Update service request status
        self.service_request.status = ServiceRequest.Status.IN_PROGRESS
        self.service_request.save()
    
    def complete_service(self):
        """Mark service as completed."""
        self.status = self.Status.COMPLETED
        self.completed_at = models.DateTimeField(auto_now=True).value_from_object(self)
        self.save()
    
    def release_funds(self):
        """Release funds to technician."""
        if self.status != self.Status.COMPLETED:
            raise ValueError("Cannot release funds for non-completed service")
        
        self.status = self.Status.RELEASED
        self.released_at = models.DateTimeField(auto_now=True).value_from_object(self)
        self.save()
        
        # Create payout record
        Payout.objects.create(
            technician=self.technician,
            escrow=self,
            amount=self.technician_amount,
            status=Payout.Status.PENDING
        )
        
        # Create transaction records
        Transaction.objects.create(
            user=self.customer,
            escrow=self,
            transaction_type=Transaction.Type.DEBIT,
            amount=self.amount,
            description=_('Service payment')
        )
        
        Transaction.objects.create(
            user=self.technician,
            escrow=self,
            transaction_type=Transaction.Type.CREDIT,
            amount=self.technician_amount,
            description=_('Service earnings')
        )
        
        # Platform fee transaction
        Transaction.objects.create(
            user=None,  # Platform account
            escrow=self,
            transaction_type=Transaction.Type.CREDIT,
            amount=self.platform_fee,
            description=_('Platform fee')
        )


class Transaction(models.Model):
    """Transaction model for recording all financial transactions."""
    
    class Type(models.TextChoices):
        CREDIT = 'credit', _('Credit')
        DEBIT = 'debit', _('Debit')
    
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        COMPLETED = 'completed', _('Completed')
        FAILED = 'failed', _('Failed')
        CANCELLED = 'cancelled', _('Cancelled')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='transactions',
        null=True,
        blank=True
    )
    escrow = models.ForeignKey(
        Escrow,
        on_delete=models.CASCADE,
        related_name='transactions',
        null=True,
        blank=True
    )
    transaction_type = models.CharField(
        max_length=20,
        choices=Type.choices
    )
    amount = models.DecimalField(
        _('amount'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    description = models.CharField(_('description'), max_length=255)
    reference_id = models.CharField(
        _('reference ID'),
        max_length=255,
        blank=True
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    metadata = models.JSONField(_('metadata'), default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Transaction')
        verbose_name_plural = _('Transactions')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Transaction {self.id} - {self.transaction_type} {self.amount}"
    
    def complete(self):
        """Mark transaction as completed."""
        self.status = self.Status.COMPLETED
        self.save()
    
    def fail(self):
        """Mark transaction as failed."""
        self.status = self.Status.FAILED
        self.save()


class Payout(models.Model):
    """Payout model for technician earnings."""
    
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        PROCESSING = 'processing', _('Processing')
        COMPLETED = 'completed', _('Completed')
        FAILED = 'failed', _('Failed')
        CANCELLED = 'cancelled', _('Cancelled')
    
    class Method(models.TextChoices):
        BANK_TRANSFER = 'bank_transfer', _('Bank Transfer')
        PAYPAL = 'paypal', _('PayPal')
        STRIPE = 'stripe', _('Stripe')
        CRYPTOCURRENCY = 'cryptocurrency', _('Cryptocurrency')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='payouts'
    )
    escrow = models.OneToOneField(
        Escrow,
        on_delete=models.CASCADE,
        related_name='payout'
    )
    amount = models.DecimalField(
        _('amount'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    method = models.CharField(
        max_length=20,
        choices=Method.choices,
        default=Method.BANK_TRANSFER
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    reference_id = models.CharField(
        _('reference ID'),
        max_length=255,
        blank=True
    )
    bank_account_info = models.JSONField(
        _('bank account information'),
        default=dict,
        blank=True
    )
    processed_at = models.DateTimeField(_('processed at'), null=True, blank=True)
    completed_at = models.DateTimeField(_('completed at'), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Payout')
        verbose_name_plural = _('Payouts')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Payout {self.id} - {self.technician.email} - {self.amount}"
    
    def process(self):
        """Process the payout."""
        self.status = self.Status.PROCESSING
        self.processed_at = models.DateTimeField(auto_now=True).value_from_object(self)
        self.save()
    
    def complete(self, reference_id=''):
        """Complete the payout."""
        self.status = self.Status.COMPLETED
        self.reference_id = reference_id
        self.completed_at = models.DateTimeField(auto_now=True).value_from_object(self)
        self.save()
    
    def fail(self):
        """Fail the payout."""
        self.status = self.Status.FAILED
        self.save()


class PaymentMethod(models.Model):
    """Payment method model for users."""
    
    class Type(models.TextChoices):
        CREDIT_CARD = 'credit_card', _('Credit Card')
        DEBIT_CARD = 'debit_card', _('Debit Card')
        BANK_ACCOUNT = 'bank_account', _('Bank Account')
        PAYPAL = 'paypal', _('PayPal')
        CRYPTOCURRENCY = 'cryptocurrency', _('Cryptocurrency')
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='payment_methods'
    )
    type = models.CharField(
        max_length=20,
        choices=Type.choices
    )
    name = models.CharField(_('name'), max_length=100)
    is_default = models.BooleanField(_('default'), default=False)
    is_verified = models.BooleanField(_('verified'), default=False)
    token = models.CharField(_('payment token'), max_length=255, blank=True)
    metadata = models.JSONField(_('metadata'), default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Payment Method')
        verbose_name_plural = _('Payment Methods')
        ordering = ['-is_default', '-created_at']
        unique_together = ['user', 'type', 'token']
    
    def __str__(self):
        return f"{self.user.email} - {self.name}"
    
    def save(self, *args, **kwargs):
        # Ensure only one default payment method per user
        if self.is_default:
            PaymentMethod.objects.filter(user=self.user).update(is_default=False)
        super().save(*args, **kwargs)


class PaymentGateway(models.Model):
    """Payment gateway configuration model."""
    
    class GatewayType(models.TextChoices):
        ZARINPAL = 'zarinpal', _('Zarinpal')
        STRIPE = 'stripe', _('Stripe')
        PAYPAL = 'paypal', _('PayPal')
        RAZORPAY = 'razorpay', _('Razorpay')
    
    name = models.CharField(_('name'), max_length=100)
    gateway_type = models.CharField(
        max_length=20,
        choices=GatewayType.choices
    )
    is_active = models.BooleanField(_('active'), default=True)
    is_sandbox = models.BooleanField(_('sandbox mode'), default=True)
    configuration = models.JSONField(_('configuration'), default=dict)
    supported_currencies = models.JSONField(
        _('supported currencies'),
        default=list
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Payment Gateway')
        verbose_name_plural = _('Payment Gateways')
        ordering = ['-is_active', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.gateway_type})"
    
    @property
    def is_zarinpal(self):
        return self.gateway_type == self.GatewayType.ZARINPAL
    
    @property
    def is_stripe(self):
        return self.gateway_type == self.GatewayType.STRIPE