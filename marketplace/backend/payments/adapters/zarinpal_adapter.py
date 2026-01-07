"""
Zarinpal payment adapter for the marketplace.

This module provides integration with Zarinpal payment gateway including
sandbox and production modes, payment creation, verification, and webhook handling.
"""

import requests
import json
import hashlib
from decimal import Decimal
from typing import Dict, Optional, Tuple
from django.conf import settings
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


class ZarinpalAdapter:
    """Zarinpal payment gateway adapter."""
    
    def __init__(self):
        self.merchant_id = settings.ZARINPAL_MERCHANT_ID
        self.sandbox = settings.ZARINPAL_SANDBOX
        
        # API URLs
        if self.sandbox:
            self.base_url = "https://sandbox.zarinpal.com/pg"
        else:
            self.base_url = "https://www.zarinpal.com/pg"
        
        self.payment_request_url = f"{self.base_url}/rest/WebGate/PaymentRequest.json"
        self.payment_verification_url = f"{self.base_url}/rest/WebGate/PaymentVerification.json"
        self.payment_start_url = f"{self.base_url}/StartPay/"
    
    def create_payment(
        self,
        amount: Decimal,
        description: str,
        callback_url: str,
        metadata: Optional[Dict] = None,
        mobile: Optional[str] = None,
        email: Optional[str] = None
    ) -> Tuple[bool, Dict]:
        """
        Create a new payment request with Zarinpal.
        
        Args:
            amount: Payment amount in IRR (Rials)
            description: Payment description
            callback_url: Callback URL for payment result
            metadata: Additional metadata (optional)
            mobile: Customer mobile number (optional)
            email: Customer email (optional)
        
        Returns:
            Tuple of (success: bool, response_data: dict)
        """
        try:
            # Validate amount (minimum 100 Toman = 1000 Rials)
            if amount < 1000:
                return False, {
                    'error': _('Minimum payment amount is 1000 Rials (1 Toman)')
                }
            
            # Prepare payment data
            data = {
                'MerchantID': self.merchant_id,
                'Amount': int(amount),
                'Description': description,
                'CallbackURL': callback_url,
            }
            
            # Add optional fields
            if mobile:
                data['Mobile'] = mobile
            if email:
                data['Email'] = email
            
            # Add metadata to description if provided
            if metadata:
                metadata_str = json.dumps(metadata, ensure_ascii=False)
                data['Description'] = f"{description} | Metadata: {metadata_str}"
            
            # Make payment request
            response = requests.post(
                self.payment_request_url,
                json=data,
                timeout=30,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code != 200:
                logger.error(f"Zarinpal API error: {response.status_code} - {response.text}")
                return False, {
                    'error': _('Payment gateway connection failed')
                }
            
            result = response.json()
            
            # Check response status
            if result.get('Status') == 100:
                authority = result.get('Authority')
                payment_url = f"{self.payment_start_url}{authority}"
                
                return True, {
                    'authority': authority,
                    'payment_url': payment_url,
                    'status': result.get('Status'),
                    'message': result.get('Message', 'Payment created successfully')
                }
            else:
                error_message = self._get_error_message(result.get('Status'))
                logger.error(f"Zarinpal payment creation failed: {result}")
                return False, {
                    'error': error_message,
                    'status': result.get('Status'),
                    'message': result.get('Message')
                }
        
        except requests.RequestException as e:
            logger.error(f"Zarinpal connection error: {str(e)}")
            return False, {
                'error': _('Connection to payment gateway failed')
            }
        except Exception as e:
            logger.error(f"Zarinpal unexpected error: {str(e)}")
            return False, {
                'error': _('An unexpected error occurred')
            }
    
    def verify_payment(
        self,
        authority: str,
        amount: Decimal
    ) -> Tuple[bool, Dict]:
        """
        Verify payment with Zarinpal.
        
        Args:
            authority: Payment authority from callback
            amount: Original payment amount
        
        Returns:
            Tuple of (success: bool, response_data: dict)
        """
        try:
            # Prepare verification data
            data = {
                'MerchantID': self.merchant_id,
                'Authority': authority,
                'Amount': int(amount),
            }
            
            # Make verification request
            response = requests.post(
                self.payment_verification_url,
                json=data,
                timeout=30,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code != 200:
                logger.error(f"Zarinpal verification API error: {response.status_code}")
                return False, {
                    'error': _('Payment verification failed')
                }
            
            result = response.json()
            
            # Check verification status
            if result.get('Status') == 100:
                ref_id = result.get('RefID')
                return True, {
                    'ref_id': ref_id,
                    'status': result.get('Status'),
                    'message': result.get('Message', 'Payment verified successfully')
                }
            else:
                error_message = self._get_error_message(result.get('Status'))
                logger.error(f"Zarinpal verification failed: {result}")
                return False, {
                    'error': error_message,
                    'status': result.get('Status'),
                    'message': result.get('Message')
                }
        
        except requests.RequestException as e:
            logger.error(f"Zarinpal verification connection error: {str(e)}")
            return False, {
                'error': _('Connection to payment gateway failed')
            }
        except Exception as e:
            logger.error(f"Zarinpal verification unexpected error: {str(e)}")
            return False, {
                'error': _('An unexpected error occurred')
            }
    
    def create_payment_url(self, authority: str) -> str:
        """Create payment URL from authority."""
        return f"{self.payment_start_url}{authority}"
    
    def _get_error_message(self, status_code: int) -> str:
        """Get error message for Zarinpal status code."""
        error_messages = {
            -1: _('Submitted information is incomplete or invalid'),
            -2: _('Merchant ID or IP is incorrect'),
            -3: _('Amount should be at least 100 Toman'),
            -4: _('Approval level is lower than silver'),
            -11: _('Request not found'),
            -12: _('You cannot edit this request'),
            -21: _('No financial operation found'),
            -22: _('Unsuccessful transaction'),
            -33: _('Transaction amount does not match amount paid'),
            -34: _('Transaction amount exceeds limit'),
            -40: _('No permission to perform operation'),
            -41: _('Additional data is invalid'),
            -42: _('Session expired'),
            -54: _('Request archived'),
            101: _('Operation successful but payment verification had already been done'),
        }
        
        return error_messages.get(status_code, _('Unknown error occurred'))


class ZarinpalWebhookHandler:
    """Handler for Zarinpal webhook callbacks."""
    
    def __init__(self):
        self.adapter = ZarinpalAdapter()
    
    def handle_callback(self, request_data: Dict) -> Dict:
        """
        Handle Zarinpal payment callback.
        
        Args:
            request_data: Callback data from Zarinpal
        
        Returns:
            Response data
        """
        try:
            authority = request_data.get('Authority')
            status = request_data.get('Status')
            
            if not authority:
                return {
                    'success': False,
                    'error': _('Missing authority parameter')
                }
            
            # In production, verify the callback signature
            # TODO: Implement signature verification for production
            # signature = request_data.get('signature')
            # if not self.verify_signature(request_data, signature):
            #     return {
            #         'success': False,
            #         'error': _('Invalid callback signature')
            #     }
            
            if status == 'OK':
                # Payment was successful, verify with Zarinpal
                # TODO: Get the original amount from database using authority
                # For now, we'll return success and let the view handle verification
                return {
                    'success': True,
                    'authority': authority,
                    'status': 'OK',
                    'message': _('Payment was successful')
                }
            else:
                # Payment was cancelled or failed
                return {
                    'success': False,
                    'error': _('Payment was cancelled or failed'),
                    'authority': authority,
                    'status': status
                }
        
        except Exception as e:
            logger.error(f"Zarinpal webhook handler error: {str(e)}")
            return {
                'success': False,
                'error': _('An error occurred while processing payment callback')
            }
    
    def verify_signature(self, request_data: Dict, signature: str) -> bool:
        """
        Verify callback signature (for production use).
        
        TODO: Implement actual signature verification based on Zarinpal docs
        """
        # This is a placeholder - implement actual signature verification
        # based on Zarinpal's documentation for production use
        return True


class MockZarinpalAdapter:
    """Mock adapter for development and testing."""
    
    def create_payment(
        self,
        amount: Decimal,
        description: str,
        callback_url: str,
        metadata: Optional[Dict] = None,
        mobile: Optional[str] = None,
        email: Optional[str] = None
    ) -> Tuple[bool, Dict]:
        """Mock payment creation."""
        # Generate mock authority
        authority = f"mock_authority_{uuid.uuid4().hex[:16]}"
        payment_url = f"http://localhost:3000/mock-payment/{authority}"
        
        return True, {
            'authority': authority,
            'payment_url': payment_url,
            'status': 100,
            'message': 'Mock payment created successfully'
        }
    
    def verify_payment(
        self,
        authority: str,
        amount: Decimal
    ) -> Tuple[bool, Dict]:
        """Mock payment verification."""
        # Generate mock reference ID
        ref_id = f"mock_ref_{uuid.uuid4().hex[:16]}"
        
        return True, {
            'ref_id': ref_id,
            'status': 100,
            'message': 'Mock payment verified successfully'
        }


def get_payment_adapter():
    """Get the appropriate payment adapter."""
    if settings.ZARINPAL_SANDBOX:
        return MockZarinpalAdapter()
    else:
        return ZarinpalAdapter()


# Example usage and integration notes
"""
# Integration Example:

# In your view:
from payments.adapters.zarinpal_adapter import get_payment_adapter

def fund_escrow(request, escrow_id):
    escrow = Escrow.objects.get(id=escrow_id)
    adapter = get_payment_adapter()
    
    # Create payment
    success, response = adapter.create_payment(
        amount=escrow.amount,
        description=f"Service payment for {escrow.service_request.title}",
        callback_url=request.build_absolute_uri(
            reverse('payments:callback', args=[escrow.id])
        ),
        mobile=escrow.customer.phone_number,
        email=escrow.customer.email
    )
    
    if success:
        # Save authority to escrow for later verification
        escrow.payment_reference = response['authority']
        escrow.save()
        
        # Redirect to payment URL
        return redirect(response['payment_url'])
    else:
        # Handle error
        return render(request, 'payment_error.html', {'error': response['error']})

# In callback view:
def payment_callback(request, escrow_id):
    handler = ZarinpalWebhookHandler()
    result = handler.handle_callback(request.GET)
    
    if result['success']:
        # Verify payment
        escrow = Escrow.objects.get(id=escrow_id)
        adapter = get_payment_adapter()
        
        success, verification = adapter.verify_payment(
            authority=result['authority'],
            amount=escrow.amount
        )
        
        if success:
            # Fund the escrow
            escrow.fund(verification['ref_id'])
            return redirect('payments:success')
    
    return redirect('payments:failed')

# Production Security Checklist:
# 1. Implement webhook signature verification
# 2. Use HTTPS for all payment URLs
# 3. Implement rate limiting for payment endpoints
# 4. Log all payment transactions
# 5. Implement idempotency keys
# 6. Validate amounts match expected values
# 7. Use secure callback URLs with authentication
# 8. Implement dispute handling mechanisms
"""