# API Documentation - Service Marketplace

## Overview
Complete REST API documentation for the bilingual (Persian/English) service marketplace with Zarinpal payment integration, KavehNegar SMS, and real-time messaging.

## Base URL
```
Development: http://localhost:8000/api/v1/
Production: https://your-domain.com/api/v1/
```

## Authentication
The API uses JWT (JSON Web Token) authentication. All protected endpoints require the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

## Language Support
Add `Accept-Language` header for Persian/English content:
```
Accept-Language: fa  # Persian (default)
Accept-Language: en  # English
```

---

## Authentication Endpoints

### 1. Register User
**POST** `/auth/register/`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123",
  "first_name": "علی",
  "last_name": "احمدی",
  "phone_number": "+989123456789",
  "user_type": "customer"  // "customer" or "technician"
}
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "first_name": "علی",
    "last_name": "احمدی",
    "phone_number": "+989123456789",
    "user_type": "customer"
  },
  "tokens": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
  }
}
```

### 2. Login
**POST** `/auth/login/`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "first_name": "علی",
    "last_name": "احمدی",
    "phone_number": "+989123456789",
    "user_type": "customer"
  },
  "tokens": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
  }
}
```

### 3. Refresh Token
**POST** `/auth/token/refresh/`

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 4. Logout
**POST** `/auth/logout/`
**Headers:** Authorization: Bearer <token>

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

---

## User Profile Endpoints

### 5. Get User Profile
**GET** `/profile/`
**Headers:** Authorization: Bearer <token>

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "first_name": "علی",
  "last_name": "احمدی",
  "phone_number": "+989123456789",
  "user_type": "customer",
  "avatar": "http://localhost:8000/media/avatars/user123.jpg",
  "profile": {
    "bio": "کاربر فعال در حوزه خدمات خانگی",
    "location": "تهران، ایران",
    "preferred_language": "fa"
  }
}
```

### 6. Update User Profile
**PUT** `/profile/`
**Headers:** Authorization: Bearer <token>

**Request Body:**
```json
{
  "first_name": "علی",
  "last_name": "احمدی",
  "bio": "کاربر فعال در حوزه خدمات خانگی",
  "location": "تهران، ایران",
  "preferred_language": "fa"
}
```

### 7. Upload Avatar
**POST** `/profile/avatar/`
**Headers:** Authorization: Bearer <token>

**Form Data:**
```
avatar: <file upload>
```

---

## Technician Profile Endpoints

### 8. Create Technician Profile
**POST** `/technician/profile/`
**Headers:** Authorization: Bearer <token>

**Request Body:**
```json
{
  "bio": "تکنیسین حرفه‌ای برق و تاسیسات",
  "skills": [1, 2, 3],  // Skill IDs
  "experience_years": 8,
  "certifications": ["گواهی‌نامه فنی حرفه‌ای"],
  "business_name": "خدمات برق احمدی",
  "service_areas": ["تهران", "کرج"],
  "hourly_rate": 150000,
  "available_from": "08:00:00",
  "available_to": "20:00:00",
  "working_days": ["monday", "tuesday", "wednesday", "thursday", "friday"]
}
```

### 9. Update Technician Profile
**PUT** `/technician/profile/`
**Headers:** Authorization: Bearer <token>

### 10. Get Technician Profile
**GET** `/technician/profile/{id}/`

**Response:**
```json
{
  "id": 1,
  "user": {
    "id": 2,
    "first_name": "رضا",
    "last_name": "محمدی",
    "avatar": "http://localhost:8000/media/avatars/technician123.jpg",
    "rating": 4.8,
    "total_reviews": 45
  },
  "bio": "تکنیسین حرفه‌ای برق و تاسیسات",
  "skills": [
    {
      "id": 1,
      "name": "برق‌کاری ساختمان",
      "icon": "electricity",
      "description": "نصب و تعمیر سیستم‌های برقی"
    }
  ],
  "experience_years": 8,
  "certifications": ["گواهی‌نامه فنی حرفه‌ای"],
  "business_name": "خدمات برق احمدی",
  "service_areas": ["تهران", "کرج"],
  "hourly_rate": 150000,
  "available_from": "08:00:00",
  "available_to": "20:00:00",
  "working_days": ["monday", "tuesday", "wednesday", "thursday", "friday"],
  "is_verified": true,
  "verification_status": "verified",
  "rating": 4.8,
  "total_reviews": 45,
  "total_services": 120
}
```

---

## Service Categories Endpoints

### 11. List Categories
**GET** `/categories/`

**Response:**
```json
{
  "count": 15,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "خدمات برقی",
      "slug": "electrical-services",
      "icon": "electricity",
      "description": "تمام خدمات مربوط به سیستم‌های برقی",
      "parent": null,
      "children": [
        {
          "id": 2,
          "name": "نصب کلید و پریز",
          "slug": "switch-installation",
          "icon": "switch",
          "description": "نصب و تعمیر کلید و پریز برقی"
        }
      ]
    }
  ]
}
```

### 12. Get Category Details
**GET** `/categories/{id}/`

---

## Service Request Endpoints

### 13. Create Service Request
**POST** `/service-requests/`
**Headers:** Authorization: Bearer <token>

**Request Body:**
```json
{
  "title": "تعمیر سیم‌کشی برق آشپزخانه",
  "description": "سیم‌کشی برق آشپزخانه نیاز به تعمیر و بازبینی دارد",
  "category": 1,
  "subcategory": 2,
  "location": {
    "address": "تهران، خیابان ولیعصر، کوچه ۱۵",
    "latitude": 35.6892,
    "longitude": 51.3890
  },
  "preferred_date": "2024-12-15",
  "preferred_time": "14:00",
  "budget": 200000,
  "urgency": "normal",  // "low", "normal", "high", "emergency"
  "images": ["image1.jpg", "image2.jpg"],
  "requirements": ["تجربه کاری بالای ۵ سال", "داشتن بیمه"]
}
```

**Response:**
```json
{
  "id": 1,
  "title": "تعمیر سیم‌کشی برق آشپزخانه",
  "description": "سیم‌کشی برق آشپزخانه نیاز به تعمیر و بازبینی دارد",
  "customer": {
    "id": 1,
    "first_name": "علی",
    "last_name": "احمدی",
    "avatar": "http://localhost:8000/media/avatars/user123.jpg"
  },
  "category": {
    "id": 1,
    "name": "خدمات برقی",
    "icon": "electricity"
  },
  "subcategory": {
    "id": 2,
    "name": "نصب کلید و پریز",
    "icon": "switch"
  },
  "location": {
    "address": "تهران، خیابان ولیعصر، کوچه ۱۵",
    "latitude": 35.6892,
    "longitude": 51.3890
  },
  "preferred_date": "2024-12-15",
  "preferred_time": "14:00",
  "budget": 200000,
  "urgency": "normal",
  "status": "open",  // "open", "in_progress", "completed", "cancelled"
  "images": ["http://localhost:8000/media/service_requests/image1.jpg"],
  "requirements": ["تجربه کاری بالای ۵ سال", "داشتن بیمه"],
  "created_at": "2024-12-10T10:30:00Z",
  "updated_at": "2024-12-10T10:30:00Z",
  "bids_count": 0
}
```

### 14. List Service Requests
**GET** `/service-requests/`
**Headers:** Authorization: Bearer <token>

**Query Parameters:**
```
?page=1&page_size=10&status=open&category=1&location=tehran&sort=newest
```

### 15. Get Service Request Details
**GET** `/service-requests/{id}/`
**Headers:** Authorization: Bearer <token>

### 16. Update Service Request Status
**PATCH** `/service-requests/{id}/status/`
**Headers:** Authorization: Bearer <token>

**Request Body:**
```json
{
  "status": "cancelled",
  "reason": "تغییر در برنامه زمانی"
}
```

---

## Bidding Endpoints

### 17. Create Bid
**POST** `/service-requests/{id}/bids/`
**Headers:** Authorization: Bearer <token>

**Request Body:**
```json
{
  "price": 180000,
  "estimated_duration": "3",
  "estimated_duration_unit": "hours",  // "minutes", "hours", "days"
  "message": "با توجه به تجربه کاری در این زمینه، می‌توانم این کار را با کیفیت بالا انجام دهم",
  "available_from": "2024-12-15T09:00:00Z",
  "available_to": "2024-12-15T18:00:00Z"
}
```

**Response:**
```json
{
  "id": 1,
  "service_request": 1,
  "technician": {
    "id": 2,
    "first_name": "رضا",
    "last_name": "محمدی",
    "avatar": "http://localhost:8000/media/avatars/technician123.jpg",
    "rating": 4.8,
    "total_reviews": 45,
    "business_name": "خدمات برق احمدی",
    "hourly_rate": 150000
  },
  "price": 180000,
  "estimated_duration": "3",
  "estimated_duration_unit": "hours",
  "message": "با توجه به تجربه کاری در این زمینه...",
  "available_from": "2024-12-15T09:00:00Z",
  "available_to": "2024-12-15T18:00:00Z",
  "status": "pending",  // "pending", "accepted", "rejected", "cancelled"
  "created_at": "2024-12-10T11:00:00Z",
  "updated_at": "2024-12-10T11:00:00Z"
}
```

### 18. Accept Bid
**POST** `/bids/{id}/accept/`
**Headers:** Authorization: Bearer <token>

**Response:**
```json
{
  "success": true,
  "message": "پیشنهاد با موفقیت پذیرفته شد",
  "bid_id": 1,
  "service_request_id": 1,
  "technician": {
    "id": 2,
    "first_name": "رضا",
    "last_name": "محمدی",
    "phone_number": "+989123456788"
  }
}
```

### 19. Reject Bid
**POST** `/bids/{id}/reject/`
**Headers:** Authorization: Bearer <token>

**Request Body:**
```json
{
  "reason": "هزینه پیشنهادی بالاتر از بودجه است"
}
```

### 20. List My Bids
**GET** `/bids/my-bids/`
**Headers:** Authorization: Bearer <token>

**Query Parameters:**
```
?status=pending&page=1&page_size=10
```

---

## Payment Endpoints

### 21. Create Payment Request
**POST** `/payments/create/`
**Headers:** Authority: Bearer <token>

**Request Body:**
```json
{
  "service_request": 1,
  "amount": 180000,
  "description": "پرداخت برای خدمات برق‌کاری آشپزخانه"
}
```

**Response:**
```json
{
  "payment_id": "pay_abc123def456",
  "authority": "A00000000000000000000000000",
  "payment_url": "https://sandbox.zarinpal.com/pg/StartPay/A00000000000000000000000000",
  "amount": 180000,
  "status": "pending",
  "created_at": "2024-12-10T12:00:00Z"
}
```

### 22. Verify Payment
**POST** `/payments/verify/`
**Headers:** Authorization: Bearer <token>

**Request Body:**
```json
{
  "authority": "A00000000000000000000000000",
  "status": "OK"
}
```

**Response:**
```json
{
  "success": true,
  "payment_id": "pay_abc123def456",
  "ref_id": "12345",
  "amount": 180000,
  "status": "completed",
  "message": "پرداخت با موفقیت انجام شد",
  "service_request": {
    "id": 1,
    "title": "تعمیر سیم‌کشی برق آشپزخانه",
    "status": "paid"
  }
}
```

### 23. Get Payment History
**GET** `/payments/history/`
**Headers:** Authorization: Bearer <token>

**Query Parameters:**
```
?page=1&page_size=10&status=completed&from_date=2024-12-01&to_date=2024-12-31
```

---

## Messaging Endpoints

### 24. Send Message
**POST** `/messages/`
**Headers:** Authorization: Bearer <token>

**Request Body:**
```json
{
  "recipient": 2,
  "service_request": 1,  // optional, for context
  "message": "سلام، در مورد خدمات برق‌کاری سوال داشتم",
  "message_type": "text"  // "text", "image", "file"
}
```

### 25. Get Conversations
**GET** `/conversations/`
**Headers:** Authorization: Bearer <token>

**Response:**
```json
{
  "count": 5,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "participant": {
        "id": 2,
        "first_name": "رضا",
        "last_name": "محمدی",
        "avatar": "http://localhost:8000/media/avatars/technician123.jpg",
        "is_online": true
      },
      "last_message": {
        "id": 15,
        "message": "حتماً، در خدمت شما هستم",
        "sender": 2,
        "created_at": "2024-12-10T14:30:00Z",
        "is_read": false
      },
      "unread_count": 3,
      "created_at": "2024-12-09T10:00:00Z",
      "updated_at": "2024-12-10T14:30:00Z"
    }
  ]
}
```

### 26. Get Conversation Messages
**GET** `/conversations/{id}/messages/`
**Headers:** Authorization: Bearer <token>

**Query Parameters:**
```
?page=1&page_size=20&before_id=15
```

**Response:**
```json
{
  "count": 25,
  "next": "http://localhost:8000/api/v1/conversations/1/messages/?page=2",
  "previous": null,
  "results": [
    {
      "id": 15,
      "sender": {
        "id": 2,
        "first_name": "رضا",
        "last_name": "محمدی",
        "avatar": "http://localhost:8000/media/avatars/technician123.jpg"
      },
      "message": "حتماً، در خدمت شما هستم",
      "message_type": "text",
      "service_request": null,
      "is_read": false,
      "created_at": "2024-12-10T14:30:00Z"
    }
  ]
}
```

### 27. Mark Messages as Read
**POST** `/conversations/{id}/mark-read/`
**Headers:** Authorization: Bearer <token>

**Request Body:**
```json
{
  "message_ids": [15, 16, 17]
}
```

---

## Review and Rating Endpoints

### 28. Create Review
**POST** `/reviews/`
**Headers:** Authorization: Bearer <token>

**Request Body:**
```json
{
  "service_request": 1,
  "technician": 2,
  "rating": 5,
  "comment": "کار بی‌نقص و حرفه‌ای. کاملاً راضی هستم.",
  "quality_rating": 5,
  "punctuality_rating": 5,
  "communication_rating": 5,
  "price_rating": 4
}
```

**Response:**
```json
{
  "id": 1,
  "service_request": {
    "id": 1,
    "title": "تعمیر سیم‌کشی برق آشپزخانه"
  },
  "customer": {
    "id": 1,
    "first_name": "علی",
    "last_name": "احمدی",
    "avatar": "http://localhost:8000/media/avatars/user123.jpg"
  },
  "technician": {
    "id": 2,
    "first_name": "رضا",
    "last_name": "محمدی",
    "avatar": "http://localhost:8000/media/avatars/technician123.jpg"
  },
  "rating": 5,
  "comment": "کار بی‌نقص و حرفه‌ای. کاملاً راضی هستم.",
  "quality_rating": 5,
  "punctuality_rating": 5,
  "communication_rating": 5,
  "price_rating": 4,
  "is_verified": true,
  "created_at": "2024-12-15T16:00:00Z"
}
```

### 29. Get Technician Reviews
**GET** `/reviews/technician/{technician_id}/`

**Query Parameters:**
```
?page=1&page_size=10&rating=5
```

---

## Notification Endpoints

### 30. Get Notifications
**GET** `/notifications/`
**Headers:** Authorization: Bearer <token>

**Query Parameters:**
```
?page=1&page_size=20&is_read=false&type=service_request
```

**Response:**
```json
{
  "count": 8,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "type": "new_bid",
      "title": "پیشنهاد جدید برای درخواست شما",
      "message": "رضا محمدی پیشنهادی برای خدمات برق‌کاری شما ارسال کرده است",
      "data": {
        "service_request_id": 1,
        "bid_id": 1,
        "technician_name": "رضا محمدی"
      },
      "is_read": false,
      "created_at": "2024-12-10T15:00:00Z"
    }
  ]
}
```

### 31. Mark Notification as Read
**POST** `/notifications/{id}/mark-read/`
**Headers:** Authorization: Bearer <token>

### 32. Mark All Notifications as Read
**POST** `/notifications/mark-all-read/`
**Headers:** Authorization: Bearer <token>

---

## Search and Filter Endpoints

### 33. Search Technicians
**GET** `/search/technicians/`

**Query Parameters:**
```
?q=برق&location=تهران&skill=1&min_rating=4&hourly_rate_max=200000&available=true&page=1
```

**Response:**
```json
{
  "count": 15,
  "next": "http://localhost:8000/api/v1/search/technicians/?page=2",
  "previous": null,
  "results": [
    {
      "id": 2,
      "first_name": "رضا",
      "last_name": "محمدی",
      "business_name": "خدمات برق احمدی",
      "avatar": "http://localhost:8000/media/avatars/technician123.jpg",
      "rating": 4.8,
      "total_reviews": 45,
      "hourly_rate": 150000,
      "skills": ["برق‌کاری ساختمان", "تعمیر لوازم برقی"],
      "service_areas": ["تهران", "کرج"],
      "is_verified": true,
      "is_available": true,
      "distance": 2.5  // km
    }
  ]
}
```

### 34. Search Service Requests
**GET** `/search/service-requests/`
**Headers:** Authorization: Bearer <token>

**Query Parameters:**
```
?q=برق&category=1&location=تهران&urgency=high&budget_max=300000&page=1
```

---

## WebSocket Real-time Messaging

### Connection URL
```
wss://your-domain.com/ws/chat/?token=<jwt-token>
```

### Message Types

#### 1. Send Message
**Client → Server**
```json
{
  "type": "chat_message",
  "message": {
    "recipient_id": 2,
    "message": "سلام، در مورد خدمات سوال داشتم",
    "message_type": "text",
    "service_request_id": 1  // optional
  }
}
```

#### 2. Receive Message
**Server → Client**
```json
{
  "type": "chat_message",
  "message": {
    "id": 16,
    "sender_id": 2,
    "sender_name": "رضا محمدی",
    "sender_avatar": "http://localhost:8000/media/avatars/technician123.jpg",
    "message": "سلام، بله در خدمت شما هستم",
    "message_type": "text",
    "service_request": null,
    "timestamp": "2024-12-10T15:30:00Z"
  }
}
```

#### 3. Typing Indicators
**Client → Server**
```json
{
  "type": "typing_start",
  "recipient_id": 2
}
```

```json
{
  "type": "typing_stop",
  "recipient_id": 2
}
```

**Server → Client**
```json
{
  "type": "typing_indicator",
  "sender_id": 2,
  "is_typing": true
}
```

#### 4. Online Status
**Server → Client**
```json
{
  "type": "user_status",
  "user_id": 2,
  "is_online": true,
  "last_seen": "2024-12-10T15:25:00Z"
}
```

---

## Error Responses

### Standard Error Format
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "اطلاعات ارسال شده معتبر نیست",
    "details": {
      "email": ["این ایمیل قبلاً ثبت شده است"],
      "phone_number": ["شماره تلفن باید ۱۱ رقم باشد"]
    }
  }
}
```

### Common Error Codes
- `AUTHENTICATION_FAILED`: خطا در احراز هویت
- `PERMISSION_DENIED`: دسترسی غیرمجاز
- `NOT_FOUND`: منبع مورد نظر یافت نشد
- `VALIDATION_ERROR`: خطا در اعتبارسنجی داده‌ها
- `PAYMENT_ERROR`: خطا در پرداخت
- `RATE_LIMIT_EXCEEDED`: محدودیت درخواست‌ها

---

## Rate Limiting

### Default Limits
- **Authentication endpoints**: 5 requests per minute
- **API endpoints**: 100 requests per minute
- **Payment endpoints**: 10 requests per minute
- **File upload**: 5 requests per minute

### Rate Limit Headers
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640995200
```

---

## File Upload

### Supported Formats
- **Images**: JPG, JPEG, PNG, WebP (Max 5MB)
- **Documents**: PDF, DOC, DOCX (Max 10MB)
- **Videos**: MP4, MOV, AVI (Max 50MB)

### Upload Endpoint
**POST** `/upload/`
**Headers:** Authorization: Bearer <token>

**Form Data:**
```
file: <file upload>
file_type: "image"  // "image", "document", "video"
```

**Response:**
```json
{
  "file_id": "file_abc123def456",
  "url": "http://localhost:8000/media/uploads/user123/image.jpg",
  "filename": "image.jpg",
  "file_size": 2048576,
  "file_type": "image/jpeg"
}
```

---

## SMS Integration (KavehNegar)

### Send OTP
**POST** `/sms/send-otp/`

**Request Body:**
```json
{
  "phone_number": "+989123456789",
  "template": "login"  // "login", "register", "reset_password"
}
```

### Verify OTP
**POST** `/sms/verify-otp/`

**Request Body:**
```json
{
  "phone_number": "+989123456789",
  "code": "123456"
}
```

---

## Admin Endpoints (Staff Only)

### User Management
**GET** `/admin/users/`
**GET** `/admin/users/{id}/`
**PUT** `/admin/users/{id}/`
**DELETE** `/admin/users/{id}/`

### Verification Management
**GET** `/admin/verifications/`
**PUT** `/admin/verifications/{id}/`
**POST** `/admin/verifications/{id}/approve/`
**POST** `/admin/verifications/{id}/reject/`

### Payment Management
**GET** `/admin/payments/`
**GET** `/admin/payments/{id}/`
**PUT** `/admin/payments/{id}/refund/`

---

## Testing

### Test Environment
- **Base URL**: `http://localhost:8000/api/v1/`
- **Test User**: `test@example.com` / `testpass123`
- **Test Technician**: `tech@example.com` / `techpass123`

### Test Payment
- **Card Number**: `6037991234567890` (Zarinpal Test)
- **OTP Code**: `123456`

### Test SMS
- **Phone Number**: `+989000000000`
- **OTP Code**: `123456`

---

## SDK Examples

### Python (requests)
```python
import requests

# Authentication
headers = {
    'Authorization': 'Bearer your-jwt-token',
    'Accept-Language': 'fa'
}

# Create service request
response = requests.post(
    'http://localhost:8000/api/v1/service-requests/',
    headers=headers,
    json={
        'title': 'تعمیر برق آشپزخانه',
        'description': 'توضیحات مشکل',
        'category': 1,
        'budget': 200000
    }
)
```

### JavaScript (fetch)
```javascript
const headers = {
  'Authorization': 'Bearer your-jwt-token',
  'Accept-Language': 'fa',
  'Content-Type': 'application/json'
};

// Get technician profile
fetch('http://localhost:8000/api/v1/technician/profile/2/', {
  headers: headers
})
.then(response => response.json())
.then(data => console.log(data));
```

---

## Support

For API support and questions:
- **Email**: support@your-marketplace.com
- **Documentation**: https://docs.your-marketplace.com
- **Status Page**: https://status.your-marketplace.com

---

This API documentation provides comprehensive coverage of all endpoints, authentication flows, payment integration, real-time messaging, and integration examples for the bilingual service marketplace application.