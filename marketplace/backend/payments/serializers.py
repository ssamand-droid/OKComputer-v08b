"""
Payment serializers for the marketplace.

This module contains all serializers related to payment processing,
escrow management, and transaction handling.
"""

from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from decimal import Decimal
from .models import Escrow, Transaction, Payout, PaymentMethod
from services.models import ServiceRequest, Bid


class EscrowSerializer(serializers.ModelSerializer):
    """Escrow serializer."""
    
    service_request_title = serializers.CharField(
        source='service_request.title',
        read_only=True
    )
    customer_email = serializers.EmailField(
        source='customer.email',
        read_only=True
    )
    technician_email = serializers.EmailField(
        source='technician.email',
        read_only=True
    )
    
    class Meta:
        model = Escrow
        fields = [
            'id', 'service_request', 'service_request_title',
            'customer', 'customer_email', 'technician', 'technician_email',
            'amount', 'platform_fee', 'vat_amount', 'technician_amount',
            'status', 'payment_reference', 'funded_at', 'completed_at',
            'released_at', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'platform_fee', 'vat_amount', 'technician_amount',
            'payment_reference', 'funded_at', 'completed_at', 'released_at',
            'created_at', 'updated_at'
        ]


class EscrowCreateSerializer(serializers.ModelSerializer):
    """Escrow creation serializer."""
    
    bid_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = Escrow
        fields = ['bid_id']
    
    def validate_bid_id(self, value):
        """Validate bid ID."""
        try:
            bid = Bid.objects.get(id=value)
            if bid.status != Bid.Status.ACCEPTED:
                raise serializers.ValidationError(
                    _('Bid must be accepted to create escrow.')
                )
            return bid
        except Bid.DoesNotExist:
            raise serializers.ValidationError(_('Invalid bid ID.'))
    
    def create(self, validated_data):
        bid = validated_data.pop('bid_id')
        
        # Check if escrow already exists
        if hasattr(bid, 'escrow'):
            raise serializers.ValidationError(
                _('Escrow already exists for this bid.')
            )
        
        escrow = Escrow.objects.create(
            service_request=bid.service_request,
            bid=bid,
            customer=bid.service_request.customer,
            technician=bid.technician,
            amount=bid.price
        )
        
        return escrow


class FundEscrowSerializer(serializers.Serializer):
    """Fund escrow serializer."""
    
    payment_method = serializers.CharField(max_length=20, default='zarinpal')
    
    def validate_payment_method(self, value):
        """Validate payment method."""
        allowed_methods = ['zarinpal', 'stripe', 'paypal']
        if value not in allowed_methods:
            raise serializers.ValidationError(
                _('Invalid payment method.')
            )
        return value


class TransactionSerializer(serializers.ModelSerializer):
    """Transaction serializer."""
    
    user_email = serializers.EmailField(
        source='user.email',
        read_only=True,
        allow_null=True
    )
    escrow_id = serializers.UUIDField(
        source='escrow.id',
        read_only=True,
        allow_null=True
    )
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'user', 'user_email', 'escrow', 'escrow_id',
            'transaction_type', 'amount', 'description',
            'reference_id', 'status', 'metadata', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class PayoutSerializer(serializers.ModelSerializer):
    """Payout serializer."""
    
    technician_email = serializers.EmailField(
        source='technician.email',
        read_only=True
    )
    escrow_id = serializers.UUIDField(
        source='escrow.id',
        read_only=True
    )
    
    class Meta:
        model = Payout
        fields = [
            'id', 'technician', 'technician_email', 'escrow', 'escrow_id',
            'amount', 'method', 'status', 'reference_id',
            'bank_account_info', 'processed_at', 'completed_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'amount', 'processed_at', 'completed_at',
            'created_at', 'updated_at'
        ]


class PaymentMethodSerializer(serializers.ModelSerializer):
    """Payment method serializer."""
    
    class Meta:
        model = PaymentMethod
        fields = [
            'id', 'type', 'name', 'is_default', 'is_verified',
            'token', 'metadata', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_token(self, value):
        """Validate payment token."""
        if len(value) < 10:
            raise serializers.ValidationError(
                _('Payment token is too short.')
            )
        return value


class PaymentVerificationSerializer(serializers.Serializer):
    """Payment verification serializer."""
    
    authority = serializers.CharField(max_length=255)
    status = serializers.CharField(max_length=20)
    
    def validate(self, attrs):
        if attrs['status'] not in ['OK', 'NOK']:
            raise serializers.ValidationError(
                _('Invalid payment status.')
            )
        return attrs


class PaymentRefundSerializer(serializers.Serializer):
    """Payment refund serializer."""
    
    amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    reason = serializers.CharField(max_length=255)
    
    def validate_amount(self, value):
        """Validate refund amount."""
        escrow = self.context.get('escrow')
        if escrow and value > escrow.amount:
            raise serializers.ValidationError(
                _('Refund amount cannot exceed escrow amount.')
            )
        return value


class PaymentStatisticsSerializer(serializers.Serializer):
    """Payment statistics serializer."""
    
    total_transactions = serializers.IntegerField()
    total_amount = serializers.DecimalField(max_digits=15, decimal_places=2)
    successful_transactions = serializers.IntegerField()
    failed_transactions = serializers.IntegerField()
    pending_transactions = serializers.IntegerField()
    
    total_escrows = serializers.IntegerField()
    active_escrows = serializers.IntegerField()
    completed_escrows = serializers.IntegerField()
    
    total_payouts = serializers.IntegerField()
    pending_payouts = serializers.IntegerField()
    completed_payouts = serializers.IntegerField()
    
    platform_revenue = serializers.DecimalField(max_digits=15, decimal_places=2)
    vat_amount = serializers.DecimalField(max_digits=15, decimal_places=2)


class PaymentGatewayConfigSerializer(serializers.Serializer):
    """Payment gateway configuration serializer."""
    
    zarinpal_enabled = serializers.BooleanField()
    zarinpal_sandbox = serializers.BooleanField()
    stripe_enabled = serializers.BooleanField()
    stripe_publishable_key = serializers.CharField()
    supported_currencies = serializers.ListField(
        child=serializers.CharField()
    )
    min_payment_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    max_payment_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )


class BankAccountSerializer(serializers.Serializer):
    """Bank account information serializer."""
    
    account_number = serializers.CharField(max_length=50)
    iban = serializers.CharField(max_length=50)
    bank_name = serializers.CharField(max_length=100)
    account_holder_name = serializers.CharField(max_length=255)
    
    def validate_iban(self, value):
        """Validate IBAN format."""
        if not value.startswith('IR'):
            raise serializers.ValidationError(
                _('Invalid Iranian IBAN format.')
            )
        return value