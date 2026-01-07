# Persian Service Marketplace

A bilingual (Persian-English) two-sided service marketplace built with Django REST Framework and React.

## Features

- **Bilingual Support**: Persian (RTL) and English interfaces
- **Two User Roles**: Customers and Technicians/Contractors
- **Service Marketplace**: Service requests, bidding system, and escrow payments
- **Payment Integration**: Zarinpal payment gateway with sandbox support
- **SMS Integration**: KavehNegar SMS service for OTP and notifications
- **Real-time Messaging**: Internal messaging system with WebSocket support
- **Verification System**: Technician verification with document uploads
- **Internationalization**: Full i18n support with django-parler and react-i18next

## Quick Start

### Using Docker (Recommended)

```bash
docker-compose up --build
```

### Using Conda

```bash
# Create environment
conda env create -f environment.yml
conda activate marketplace

# Setup database
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Project Structure

```
marketplace/
├── backend/                 # Django backend
│   ├── config/             # Django settings and configuration
│   ├── accounts/           # User management and authentication
│   ├── services/           # Service marketplace logic
│   ├── payments/           # Payment processing with Zarinpal
│   ├── messaging/          # Internal messaging system
│   ├── notifications/      # SMS and push notifications
│   ├── storage/            # File storage adapters
│   └── utils/              # Utility functions and helpers
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── i18n/           # Internationalization
│   │   └── utils/          # Utility functions
│   └── public/
├── docker/                 # Docker configuration
├── scripts/                # Utility scripts
└── docs/                   # Documentation
```

## Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/marketplace

# Django
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Zarinpal Payment
ZARINPAL_MERCHANT_ID=your-merchant-id
ZARINPAL_SANDBOX=True

# KavehNegar SMS
KAVEHNEGAR_API_KEY=your-api-key

# Storage
DEFAULT_FILE_STORAGE=storages.backends.s3boto3.S3Boto3Storage
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET_NAME=marketplace

# Redis/Channels
REDIS_URL=redis://localhost:6379

# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email
EMAIL_HOST_PASSWORD=your-password
```

## API Documentation

### Authentication

- `POST /api/auth/signup/` - User registration
- `POST /api/auth/login/` - User login (JWT)
- `POST /api/auth/refresh/` - Token refresh
- `POST /api/auth/logout/` - User logout

### Technician Onboarding

- `POST /api/technicians/profile/` - Create technician profile
- `POST /api/technicians/documents/` - Upload verification documents
- `GET /api/technicians/verification-status/` - Check verification status

### Service Marketplace

- `GET /api/services/categories/` - List service categories
- `POST /api/services/requests/` - Create service request
- `GET /api/services/requests/` - List service requests
- `POST /api/services/bids/` - Submit bid
- `POST /api/services/bids/{id}/accept/` - Accept bid

### Payments

- `POST /api/payments/escrow/fund/` - Fund escrow
- `POST /api/payments/escrow/{id}/release/` - Release escrow
- `GET /api/payments/transactions/` - List transactions

### Messaging

- `GET /api/messaging/conversations/` - List conversations
- `POST /api/messaging/conversations/` - Create conversation
- `GET /api/messaging/conversations/{id}/messages/` - Get messages
- `POST /api/messaging/messages/` - Send message
- `WS /ws/messaging/{conversation_id}/` - WebSocket for real-time messages

## Development

### Running Tests

```bash
pytest
```

### Code Style

```bash
black .
flake8
```

### Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Internationalization

```bash
# Backend
python manage.py makemessages -l fa
python manage.py compilemessages

# Frontend
npm run extract
npm run compile
```

## Production Deployment

### Security Checklist

- [ ] Use HTTPS
- [ ] Configure CORS properly
- [ ] Set up rate limiting
- [ ] Enable HSTS
- [ ] Configure CSP headers
- [ ] Use strong passwords
- [ ] Enable 2FA for admin
- [ ] Regular security updates

### Payment Configuration

- [ ] Set Zarinpal to production mode
- [ ] Configure webhook URL
- [ ] Set up TLS certificate
- [ ] Implement webhook verification
- [ ] Set up dispute handling

### SMS Configuration

- [ ] Configure KavehNegar production API
- [ ] Set up opt-out handling
- [ ] Configure message templates
- [ ] Implement rate limiting

### Storage Configuration

- [ ] Set up S3 lifecycle rules
- [ ] Configure backup strategy
- [ ] Set up access controls
- [ ] Enable versioning

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.