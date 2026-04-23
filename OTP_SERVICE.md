# OTP Service Configuration

## Overview
The OTP service generates and sends verification codes via SMS (Hubtel) and Email (SMTP).

## Features
- ✅ 6-digit OTP generation with expiry (10 minutes)
- ✅ SMS delivery via Hubtel API
- ✅ Email delivery via SMTP
- ✅ In-memory OTP storage (use Redis for production)
- ✅ Attempt tracking (max 3 attempts before lockout)

## Setup

### 1. Hubtel SMS Integration

Add your Hubtel credentials to `.env`:

```bash
HUBTEL_CLIENT_ID=your_hubtel_client_id
HUBTEL_CLIENT_SECRET=your_hubtel_client_secret
```

If not configured, the service runs in "dummy mode" (returns success without sending SMS).

### 2. SMTP Email Integration

Add your SMTP credentials to `.env`:

```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_FROM_EMAIL=your_email@gmail.com
```

If not configured, the service runs in "dummy mode" (returns success without sending email).

## Endpoints

### Authentication Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/register` | POST | Register new user (sends OTP) |
| `/auth/login` | POST | User login |
| `/auth/request-otp-phone` | POST | Request OTP via SMS |
| `/auth/request-otp-email` | POST | Request OTP via email |
| `/auth/verify-phone` | POST | Verify phone with OTP |
| `/auth/verify-email` | POST | Verify email with token |
| `/auth/forgot-password` | POST | Request password reset |
| `/auth/reset-password` | POST | Reset password with token |

### Example Requests

#### Register (sends OTP automatically)
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Doe",
    "phone_number": "0241234567",
    "email": "john@example.com",
    "password": "TestPass123!"
  }'
```

#### Request OTP manually
```bash
# SMS
curl -X POST http://localhost:8000/auth/request-otp-phone \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "0241234567"}'

# Email
curl -X POST http://localhost:8000/auth/request-otp-email \
  -H "Content-Type: application/json" \
  -d '{"email": "john@example.com"}'
```

#### Verify Phone
```bash
curl -X POST http://localhost:8000/auth/verify-phone \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "0241234567",
    "otp": "123456"
  }'
```

## Testing

Run integration tests:
```bash
python3 /tmp/test_auth_endpoints.py
```

## OTP Service Functions

| Function | Description |
|----------|-------------|
| `generate_otp(phone_number)` | Generate OTP for phone |
| `generate_email_otp(email)` | Generate OTP for email |
| `send_otp_via_sms(phone_number)` | Send OTP via Hubtel |
| `send_otp_via_email(email)` | Send OTP via SMTP |
| `send_otp(phone_number, email)` | Send to both channels |
| `verify_otp(phone_number, otp)` | Verify phone OTP |
| `verify_email_otp(email, token)` | Verify email OTP |

## Production Notes

For production, replace the in-memory `_otp_store` with Redis:

```python
# In otp_service.py
import redis

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def generate_otp(phone_number: str) -> str:
    otp = str(secrets.randbelow(10 ** OTP_LENGTH)).zfill(OTP_LENGTH)
    expiry = int(timedelta(minutes=OTP_EXPIRY_MINUTES).total_seconds())
    redis_client.setex(f"otp:{phone_number}", expiry, otp)
    return otp
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `HUBTEL_CLIENT_ID` | Hubtel API client ID | - |
| `HUBTEL_CLIENT_SECRET` | Hubtel API secret | - |
| `SMTP_HOST` | SMTP server host | smtp.gmail.com |
| `SMTP_PORT` | SMTP port | 587 |
| `SMTP_USER` | SMTP username | - |
| `SMTP_PASSWORD` | SMTP password | - |
| `SMTP_FROM_EMAIL` | Sender email | - |
