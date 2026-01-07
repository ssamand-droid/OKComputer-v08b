"""
Custom validators for the marketplace.
"""

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.core.files.uploadedfile import UploadedFile


def validate_file_size(file: UploadedFile):
    """Validate file size (max 10MB)."""
    max_size = 10 * 1024 * 1024  # 10MB
    if file.size > max_size:
        raise ValidationError(
            _('File size cannot exceed 10MB. Current size: %(size)s'),
            params={'size': filesizeformat(file.size)}
        )


def validate_image_file(file: UploadedFile):
    """Validate image file."""
    valid_mime_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    if file.content_type not in valid_mime_types:
        raise ValidationError(_('Invalid image format. Only JPEG, PNG, GIF, and WebP are allowed.'))
    
    validate_file_size(file)


def validate_video_file(file: UploadedFile):
    """Validate video file."""
    valid_mime_types = ['video/mp4', 'video/mpeg', 'video/quicktime', 'video/webm']
    if file.content_type not in valid_mime_types:
        raise ValidationError(_('Invalid video format. Only MP4, MPEG, MOV, and WebM are allowed.'))
    
    validate_file_size(file)


def validate_document_file(file: UploadedFile):
    """Validate document file."""
    valid_mime_types = [
        'application/pdf',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'text/plain'
    ]
    if file.content_type not in valid_mime_types:
        raise ValidationError(_('Invalid document format. Only PDF, DOC, DOCX, and TXT are allowed.'))
    
    validate_file_size(file)


def validate_phone_number(phone_number: str):
    """Validate Iranian phone number."""
    import re
    
    # Remove spaces and common separators
    cleaned = phone_number.replace(' ', '').replace('-', '').replace('+', '')
    
    # Iranian mobile format: 09XXXXXXXXX
    pattern = r'^09\d{9}$'
    if not re.match(pattern, cleaned):
        raise ValidationError(_('Invalid Iranian phone number format. Use 09XXXXXXXXX.'))
    
    return cleaned


def validate_iban(iban: str):
    """Validate Iranian IBAN."""
    import re
    
    # Remove spaces and convert to uppercase
    cleaned = iban.replace(' ', '').upper()
    
    # Iranian IBAN format: IR followed by 24 digits
    pattern = r'^IR\d{24}$'
    if not re.match(pattern, cleaned):
        raise ValidationError(_('Invalid Iranian IBAN format. Use IR followed by 24 digits.'))
    
    return cleaned


def validate_national_id(national_id: str):
    """Validate Iranian national ID."""
    import re
    
    # Remove spaces and dashes
    cleaned = national_id.replace(' ', '').replace('-', '')
    
    # Iranian national ID: 10 digits
    pattern = r'^\d{10}$'
    if not re.match(pattern, cleaned):
        raise ValidationError(_('Invalid Iranian national ID format. Use 10 digits.'))
    
    # Validate check digit
    if not _validate_iranian_national_id(cleaned):
        raise ValidationError(_('Invalid Iranian national ID check digit.'))
    
    return cleaned


def _validate_iranian_national_id(national_id: str) -> bool:
    """Validate Iranian national ID check digit."""
    if len(national_id) != 10:
        return False
    
    # Convert to integers
    digits = [int(d) for d in national_id]
    
    # Calculate check digit
    check_digit = digits[9]
    sum_val = 0
    
    for i in range(9):
        sum_val += digits[i] * (10 - i)
    
    remainder = sum_val % 11
    
    if remainder < 2:
        return check_digit == remainder
    else:
        return check_digit == (11 - remainder)


def validate_business_registration_number(reg_number: str):
    """Validate Iranian business registration number."""
    import re
    
    # Remove spaces and dashes
    cleaned = reg_number.replace(' ', '').replace('-', '')
    
    # Basic format validation (alphanumeric, typically 10-15 characters)
    pattern = r'^[A-Z0-9]{10,15}$'
    if not re.match(pattern, cleaned.upper()):
        raise ValidationError(_('Invalid business registration number format.'))
    
    return cleaned.upper()


def validate_postal_code(postal_code: str):
    """Validate Iranian postal code."""
    import re
    
    # Remove spaces and dashes
    cleaned = postal_code.replace(' ', '').replace('-', '')
    
    # Iranian postal code: 10 digits
    pattern = r'^\d{10}$'
    if not re.match(pattern, cleaned):
        raise ValidationError(_('Invalid Iranian postal code format. Use 10 digits.'))
    
    return cleaned


def validate_price_range(min_price: float, max_price: float):
    """Validate price range."""
    if min_price < 0 or max_price < 0:
        raise ValidationError(_('Prices cannot be negative.'))
    
    if min_price > max_price:
        raise ValidationError(_('Minimum price cannot be greater than maximum price.'))


def validate_rating(rating: float):
    """Validate rating (0-5)."""
    if rating < 0 or rating > 5:
        raise ValidationError(_('Rating must be between 0 and 5.'))


def validate_coordinates(latitude: float, longitude: float):
    """Validate geographic coordinates."""
    if not (-90 <= latitude <= 90):
        raise ValidationError(_('Latitude must be between -90 and 90.'))
    
    if not (-180 <= longitude <= 180):
        raise ValidationError(_('Longitude must be between -180 and 180.'))


def validate_business_hours(hours: dict):
    """Validate business hours format."""
    days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
    
    for day in days:
        if day in hours:
            day_hours = hours[day]
            if not isinstance(day_hours, dict):
                raise ValidationError(_('Invalid business hours format.'))
            
            if 'open' in day_hours and 'close' in day_hours:
                # Validate time format HH:MM
                import re
                time_pattern = r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$'
                
                if not re.match(time_pattern, day_hours['open']):
                    raise ValidationError(_(f'Invalid opening time format for {day}.'))
                
                if not re.match(time_pattern, day_hours['close']):
                    raise ValidationError(_(f'Invalid closing time format for {day}.'))


from django.template.defaultfilters import filesizeformat