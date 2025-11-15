# Pet Community Platform - Secure Signup Foundation

## 🎯 Vision

A high-trust, invite-only social platform for pet owners targeting Gen-Z and all pet lovers. Think of it as a pet-centric "Instagram" that also allows owners to arrange "pet dates."

## 🔒 Security First

This application is built with **Security First** principles:
- Multi-factor verification (invite code + email + mobile)
- Industry-standard cryptographic hashing (PBKDF2 + HMAC-SHA256)
- Rate limiting and brute-force protection
- GDPR-aware data handling
- Zero hardcoded secrets
- Lean, clean, auditable code

## ✨ Current Features

### Invite-Only Signup System
- **3-Step Verification Process:**
  1. Invite code validation (cryptographically secure, one-time use)
  2. Email verification (6-digit code, 15-minute expiry)
  3. Mobile verification (6-digit code, 15-minute expiry)

### Security Features
- Multi-layer invite code hashing (PBKDF2 + HMAC-SHA256)
- Bcrypt-hashed verification codes
- JWT-based verification sessions
- Rate limiting (3 attempts per code, 3 resends per 15 minutes)
- Automatic code expiration and cleanup

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 14+
- Gmail account (for SMTP email sending)

### Installation

1. **Clone and navigate to project:**
```bash
cd /workspaces/workspaces
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your actual values
```

5. **Set up database:**
```bash
# Create PostgreSQL database
createdb petcommunity

# Run migrations
alembic upgrade head
```

6. **Generate invite codes:**
```bash
python scripts/generate_invites.py
# This creates invites.txt with 1,000 invite codes
```

7. **Start the server:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📡 API Documentation

### Base URL
```
http://localhost:8000/api/v1
```

### Endpoints

#### 1. Initiate Signup
```http
POST /signup/initiate
Content-Type: application/json

{
  "email": "user@example.com",
  "mobile_number": "+1234567890",
  "invite_code": "your-invite-code-here"
}
```

**Response (201):**
```json
{
  "user_id": "uuid",
  "verification_token": "jwt-token",
  "message": "Verification codes sent. Please verify email and mobile."
}
```

#### 2. Verify Email
```http
POST /signup/verify-email
Content-Type: application/json

{
  "verification_token": "jwt-from-step-1",
  "code": "123456"
}
```

#### 3. Verify Mobile
```http
POST /signup/verify-mobile
Content-Type: application/json

{
  "verification_token": "jwt-from-step-1",
  "code": "654321"
}
```

#### 4. Resend Code
```http
POST /signup/resend-code
Content-Type: application/json

{
  "verification_token": "jwt-from-step-1",
  "code_type": "email"
}
```

## 🧪 Testing

Run all tests:
```bash
pytest tests/ -v
```

Run specific test file:
```bash
pytest tests/test_security.py -v
```

Run with coverage:
```bash
pytest tests/ --cov=app --cov-report=html
```

## 🛠️ Development

### Code Formatting
```bash
black app/ tests/ scripts/
```

### Linting
```bash
flake8 app/ tests/ scripts/
```

## 📧 Email Configuration

### Gmail SMTP Setup
1. Enable 2-Factor Authentication on your Gmail account
2. Generate an App Password:
   - Go to Google Account → Security → 2-Step Verification → App Passwords
   - Select "Mail" and "Other (Custom name)"
   - Copy the generated password
3. Update `.env`:
   ```
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-app-password
   ```

## 📱 SMS Configuration

### Development (Simulated)
By default, SMS codes are logged to `verification_codes.log` and console.

### Production (Twilio)
1. Sign up at [twilio.com](https://www.twilio.com)
2. Get your Account SID, Auth Token, and phone number
3. Update `.env`:
   ```
   SMS_PROVIDER=twilio
   TWILIO_ACCOUNT_SID=your-sid
   TWILIO_AUTH_TOKEN=your-token
   TWILIO_FROM_NUMBER=+1234567890
   ```
4. Install Twilio SDK:
   ```bash
   pip install twilio==8.11.0
   ```

## 🔐 Security Notes

### Secrets Management
- **NEVER** commit `.env` file
- Generate new secrets for production:
  ```python
  import secrets
  print(secrets.token_urlsafe(32))  # For HMAC_PEPPER
  print(secrets.token_urlsafe(32))  # For JWT_SECRET
  ```

### Invite Code Security
- Codes use 3-layer hashing: Original → PBKDF2 → HMAC-SHA256
- 128-bit entropy minimum
- One-time use only
- Stored hashes cannot be reversed

### Verification Code Security
- 6-digit codes (1 million possibilities)
- Bcrypt hashed in database
- 15-minute expiration
- 3 attempts maximum
- Rate limited resends

## 📊 Database Schema

### Users Table
- `id` (UUID, PK)
- `email` (String, unique, indexed)
- `mobile_number` (String, unique, indexed)
- `email_verified` (Boolean)
- `mobile_verified` (Boolean)
- `created_at` (Timestamp)
- `verified_at` (Timestamp)

### Invite Codes Table
- `id` (UUID, PK)
- `hashed_code` (String, unique, indexed)
- `is_used` (Boolean)
- `used_by_user_id` (UUID, FK)
- `created_at` (Timestamp)

### Verification Codes Table
- `id` (UUID, PK)
- `user_id` (UUID, FK)
- `code_type` (String: 'email' or 'mobile')
- `hashed_code` (String)
- `is_used` (Boolean)
- `expires_at` (Timestamp)
- `attempts` (Integer)
- `created_at` (Timestamp)

## 🚧 Roadmap

- [x] Invite-only signup system
- [x] Email verification
- [x] Mobile verification
- [ ] Login/authentication system
- [ ] Pet profile creation
- [ ] Social feed
- [ ] Pet date matching

## 📄 License

Proprietary - All rights reserved

## 🤝 Contributing

This is a private project. For questions or issues, contact the development team.

---

**Built with security, privacy, and pet lovers in mind. 🐾**
