"""
KavehNegar SMS adapter for the marketplace.

This module provides integration with KavehNegar SMS gateway including
OTP sending, notification delivery, and webhook handling.
"""

import requests
import json
import time
import random
from typing import Dict, Optional, Tuple
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.core.cache import cache
import logging

logger = logging.getLogger(__name__)


class KavehNegarAdapter:
    """KavehNegar SMS gateway adapter."""
    
    def __init__(self):
        self.api_key = settings.KAVEHNEGAR_API_KEY
        self.base_url = "https://api.kavenegar.com/v1"
        self.sender_number = getattr(settings, 'KAVEHNEGAR_SENDER_NUMBER', '10004346')
        self.timeout = 30
    
    def _make_request(self, method: str, endpoint: str, data: Dict = None) -> Tuple[bool, Dict]:
        """
        Make API request to KavehNegar.
        
        Args:
            method: HTTP method (GET, POST)
            endpoint: API endpoint
            data: Request data
        
        Returns:
            Tuple of (success: bool, response_data: dict)
        """
        try:
            url = f"{self.base_url}/{self.api_key}/{endpoint}"
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': 'application/json'
            }
            
            if method.upper() == 'POST':
                response = requests.post(
                    url,
                    data=data,
                    headers=headers,
                    timeout=self.timeout
                )
            else:
                response = requests.get(
                    url,
                    headers=headers,
                    timeout=self.timeout
                )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('return', {}).get('status') == 200:
                    return True, result
                else:
                    error_msg = result.get('return', {}).get('message', 'Unknown error')
                    logger.error(f"KavehNegar API error: {error_msg}")
                    return False, {'error': error_msg}
            else:
                logger.error(f"KavehNegar HTTP error: {response.status_code}")
                return False, {'error': _('HTTP request failed')}
        
        except requests.RequestException as e:
            logger.error(f"KavehNegar connection error: {str(e)}")
            return False, {'error': _('Connection to SMS gateway failed')}
        except Exception as e:
            logger.error(f"KavehNegar unexpected error: {str(e)}")
            return False, {'error': _('An unexpected error occurred')}
    
    def send_sms(
        self,
        phone_number: str,
        message: str,
        sender: Optional[str] = None,
        template: Optional[str] = None,
        token: Optional[str] = None,
        token2: Optional[str] = None,
        token3: Optional[str] = None
    ) -> Tuple[bool, Dict]:
        """
        Send SMS using KavehNegar API.
        
        Args:
            phone_number: Recipient phone number (Iranian format)
            message: SMS message content
            sender: Sender number (optional)
            template: Template name for template-based SMS
            token: Template token 1
            token2: Template token 2
            token3: Template token 3
        
        Returns:
            Tuple of (success: bool, response_data: dict)
        """
        try:
            # Validate phone number
            if not self._validate_phone_number(phone_number):
                return False, {'error': _('Invalid phone number format')}
            
            # Prepare request data
            data = {
                'receptor': phone_number,
                'message': message,
            }
            
            if sender:
                data['sender'] = sender
            else:
                data['sender'] = self.sender_number
            
            # Use template if provided
            if template:
                endpoint = f"verify/lookup.json"
                data['template'] = template
                if token:
                    data['token'] = token
                if token2:
                    data['token2'] = token2
                if token3:
                    data['token3'] = token3
            else:
                endpoint = "sms/send.json"
            
            # Make API request
            success, response = self._make_request('POST', endpoint, data)
            
            if success:
                result = response.get('entries', [{}])[0]
                return True, {
                    'message_id': result.get('messageid'),
                    'cost': result.get('cost'),
                    'status': result.get('status'),
                    'date': result.get('date'),
                    'message': 'SMS sent successfully'
                }
            else:
                return False, response
        
        except Exception as e:
            logger.error(f"KavehNegar send SMS error: {str(e)}")
            return False, {'error': _('Failed to send SMS')}
    
    def send_otp(
        self,
        phone_number: str,
        otp: str,
        template: str = "verify",
        token2: Optional[str] = None,
        token3: Optional[str] = None
    ) -> Tuple[bool, Dict]:
        """
        Send OTP SMS using template.
        
        Args:
            phone_number: Recipient phone number
            otp: One-time password
            template: Template name
            token2: Second template token
            token3: Third template token
        
        Returns:
            Tuple of (success: bool, response_data: dict)
        """
        return self.send_sms(
            phone_number=phone_number,
            message="",  # Template handles message
            template=template,
            token=otp,
            token2=token2,
            token3=token3
        )
    
    def send_bulk_sms(
        self,
        phone_numbers: list,
        message: str,
        sender: Optional[str] = None
    ) -> Tuple[bool, Dict]:
        """
        Send bulk SMS to multiple recipients.
        
        Args:
            phone_numbers: List of phone numbers
            message: SMS message content
            sender: Sender number (optional)
        
        Returns:
            Tuple of (success: bool, response_data: dict)
        """
        try:
            # Validate phone numbers
            valid_numbers = []
            for number in phone_numbers:
                if self._validate_phone_number(number):
                    valid_numbers.append(number)
            
            if not valid_numbers:
                return False, {'error': _('No valid phone numbers provided')}
            
            # Prepare request data
            data = {
                'receptor': ','.join(valid_numbers),
                'message': message,
            }
            
            if sender:
                data['sender'] = sender
            else:
                data['sender'] = self.sender_number
            
            # Make API request
            success, response = self._make_request('POST', 'sms/send.json', data)
            
            if success:
                results = response.get('entries', [])
                sent_count = len(results)
                return True, {
                    'sent_count': sent_count,
                    'total_count': len(phone_numbers),
                    'results': results,
                    'message': f'Sent {sent_count} out of {len(phone_numbers)} SMS'
                }
            else:
                return False, response
        
        except Exception as e:
            logger.error(f"KavehNegar bulk SMS error: {str(e)}")
            return False, {'error': _('Failed to send bulk SMS')}
    
    def get_sms_status(self, message_id: str) -> Tuple[bool, Dict]:
        """
        Get SMS delivery status.
        
        Args:
            message_id: KavehNegar message ID
        
        Returns:
            Tuple of (success: bool, response_data: dict)
        """
        try:
            endpoint = f"sms/status.json?messageid={message_id}"
            success, response = self._make_request('GET', endpoint)
            
            if success:
                result = response.get('entries', [{}])[0]
                return True, {
                    'message_id': result.get('messageid'),
                    'status': result.get('status'),
                    'statustext': result.get('statustext'),
                    'date': result.get('date'),
                    'cost': result.get('cost')
                }
            else:
                return False, response
        
        except Exception as e:
            logger.error(f"KavehNegar get status error: {str(e)}")
            return False, {'error': _('Failed to get SMS status')}
    
    def get_account_info(self) -> Tuple[bool, Dict]:
        """
        Get account information and credit balance.
        
        Returns:
            Tuple of (success: bool, response_data: dict)
        """
        try:
            endpoint = "account/info.json"
            success, response = self._make_request('GET', endpoint)
            
            if success:
                result = response.get('entries', [{}])[0]
                return True, {
                    'remaincredit': result.get('remaincredit'),
                    'expiredate': result.get('expiredate'),
                    'type': result.get('type'),
                    'account_credit': result.get('account_credit')
                }
            else:
                return False, response
        
        except Exception as e:
            logger.error(f"KavehNegar account info error: {str(e)}")
            return False, {'error': _('Failed to get account info')}
    
    def _validate_phone_number(self, phone_number: str) -> bool:
        """
        Validate Iranian phone number format.
        
        Args:
            phone_number: Phone number to validate
        
        Returns:
            True if valid, False otherwise
        """
        # Remove spaces and common separators
        cleaned_number = phone_number.replace(' ', '').replace('-', '').replace('+', '')
        
        # Check if it starts with 0 or 98 (Iran country code)
        if cleaned_number.startswith('0'):
            # Iranian mobile format: 09XXXXXXXXX
            return (
                len(cleaned_number) == 11 and
                cleaned_number.startswith('09') and
                cleaned_number[2:].isdigit()
            )
        elif cleaned_number.startswith('98'):
            # International format: 989XXXXXXXXX
            return (
                len(cleaned_number) == 12 and
                cleaned_number[2:].isdigit()
            )
        elif cleaned_number.startswith('9'):
            # Short format: 9XXXXXXXXX
            return (
                len(cleaned_number) == 10 and
                cleaned_number.isdigit()
            )
        
        return False
    
    def _clean_phone_number(self, phone_number: str) -> str:
        """
        Clean and normalize phone number for API.
        
        Args:
            phone_number: Phone number to clean
        
        Returns:
            Cleaned phone number
        """
        cleaned = phone_number.replace(' ', '').replace('-', '').replace('+', '')
        
        if cleaned.startswith('0'):
            return cleaned[1:]  # Remove leading 0
        elif cleaned.startswith('98'):
            return cleaned[2:]  # Remove country code
        
        return cleaned


class KavehNegarWebhookHandler:
    """Handler for KavehNegar webhook callbacks."""
    
    def __init__(self):
        self.adapter = KavehNegarAdapter()
    
    def handle_delivery_report(self, request_data: Dict) -> Dict:
        """
        Handle SMS delivery report webhook.
        
        Args:
            request_data: Webhook data from KavehNegar
        
        Returns:
            Response data
        """
        try:
            message_id = request_data.get('messageid')
            status = request_data.get('status')
            
            if not message_id:
                return {
                    'success': False,
                    'error': _('Missing message ID')
                }
            
            # Update SMS status in database
            from .models import SMSMessage
            try:
                sms = SMSMessage.objects.get(message_id=message_id)
                
                if status == 'delivered':
                    sms.mark_as_delivered()
                elif status == 'failed':
                    sms.mark_as_failed(request_data.get('statustext', ''))
                
                return {
                    'success': True,
                    'message': 'Delivery report processed successfully'
                }
            
            except SMSMessage.DoesNotExist:
                logger.warning(f"SMS message not found: {message_id}")
                return {
                    'success': False,
                    'error': _('SMS message not found')
                }
        
        except Exception as e:
            logger.error(f"KavehNegar webhook handler error: {str(e)}")
            return {
                'success': False,
                'error': _('Failed to process delivery report')
            }


class MockKavehNegarAdapter:
    """Mock adapter for development and testing."""
    
    def __init__(self):
        self.sent_messages = []
    
    def send_sms(
        self,
        phone_number: str,
        message: str,
        sender: Optional[str] = None,
        template: Optional[str] = None,
        token: Optional[str] = None,
        token2: Optional[str] = None,
        token3: Optional[str] = None
    ) -> Tuple[bool, Dict]:
        """Mock SMS sending."""
        # Simulate random success/failure
        success = random.choice([True, True, True, False])  # 75% success rate
        
        if success:
            message_id = f"mock_msg_{int(time.time())}_{random.randint(1000, 9999)}"
            self.sent_messages.append({
                'phone_number': phone_number,
                'message': message,
                'message_id': message_id,
                'timestamp': time.time()
            })
            
            return True, {
                'message_id': message_id,
                'cost': 0.1,
                'status': 200,
                'message': 'Mock SMS sent successfully'
            }
        else:
            return False, {
                'error': 'Mock SMS sending failed',
                'status': 400
            }
    
    def send_otp(
        self,
        phone_number: str,
        otp: str,
        template: str = "verify",
        token2: Optional[str] = None,
        token3: Optional[str] = None
    ) -> Tuple[bool, Dict]:
        """Mock OTP sending."""
        return self.send_sms(
            phone_number=phone_number,
            message=f"Your OTP code is: {otp}",
            template=template,
            token=otp,
            token2=token2,
            token3=token3
        )
    
    def send_bulk_sms(
        self,
        phone_numbers: list,
        message: str,
        sender: Optional[str] = None
    ) -> Tuple[bool, Dict]:
        """Mock bulk SMS sending."""
        success_count = len(phone_numbers)
        return True, {
            'sent_count': success_count,
            'total_count': len(phone_numbers),
            'message': f'Mock sent {success_count} out of {len(phone_numbers)} SMS'
        }
    
    def get_sms_status(self, message_id: str) -> Tuple[bool, Dict]:
        """Mock SMS status check."""
        return True, {
            'message_id': message_id,
            'status': 200,
            'statustext': 'delivered',
            'date': int(time.time()),
            'cost': 0.1
        }
    
    def get_account_info(self) -> Tuple[bool, Dict]:
        """Mock account info."""
        return True, {
            'remaincredit': 1000.0,
            'expiredate': '2025-12-31',
            'type': 'postpaid',
            'account_credit': 500.0
        }


def get_sms_adapter():
    """Get the appropriate SMS adapter."""
    if settings.DEBUG or not settings.KAVEHNEGAR_API_KEY:
        return MockKavehNegarAdapter()
    else:
        return KavehNegarAdapter()


# Example usage and integration notes
"""
# Integration Example:

# In your service:
from notifications.adapters.kavehnegar_adapter import get_sms_adapter

def send_verification_sms(user, otp_code):
    adapter = get_sms_adapter()
    
    success, response = adapter.send_otp(
        phone_number=user.phone_number,
        otp=otp_code,
        template="verify"
    )
    
    if success:
        # Save SMS record
        SMSMessage.objects.create(
            recipient=user,
            phone_number=user.phone_number,
            message=f"Your verification code is: {otp_code}",
            type=SMSMessage.Type.VERIFICATION,
            message_id=response['message_id'],
            cost=response['cost']
        )
        return True
    else:
        logger.error(f"Failed to send SMS: {response['error']}")
        return False

# For notifications:
def send_service_notification(user, service_request):
    adapter = get_sms_adapter()
    
    message = f"New service request: {service_request.title}"
    
    success, response = adapter.send_sms(
        phone_number=user.phone_number,
        message=message
    )
    
    if success:
        SMSMessage.objects.create(
            recipient=user,
            phone_number=user.phone_number,
            message=message,
            type=SMSMessage.Type.TRANSACTIONAL,
            message_id=response['message_id'],
            cost=response['cost']
        )

# Production Security Checklist:
# 1. Implement rate limiting for SMS sending
# 2. Validate phone numbers before sending
# 3. Implement retry logic with exponential backoff
# 4. Log all SMS attempts for debugging
# 5. Handle opt-out requests properly
# 6. Implement delivery tracking
# 7. Use templates for consistent messaging
# 8. Monitor SMS delivery rates and costs
"""