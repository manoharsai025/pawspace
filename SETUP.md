# Pet Community - Setup Guide

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env with your actual values
```

**Generate secure secrets:**
```python
import secrets
print("HMAC_PEPPER:", secrets.token_urlsafe(32))
print("JWT_SECRET:", secrets.token_urlsafe(32))
```

### 3. Set Up Gmail SMTP (for email verification)
1. Enable 2-Factor Authentication on your Gmail account
2. Go to: Google Account → Security → 2-Step Verification → App Passwords
3. Select "Mail" and "Other (Custom name)"
4. Copy the generated 16-character password
5. Update `.env`:
   ```
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-16-char-app-password
   ```

### 4. Set Up PostgreSQL Database
```bash
# Create database
createdb petcommunity

# Update .env with your database URL
DATABASE_URL=postgresql://username:password@localhost:5432/petcommunity
```

### 5. Initialize Database
```bash
python -c "from app.database import init_db; init_db()"
```

### 6. Generate Invite Codes
```bash
python scripts/generate_invites.py
# This creates invites.txt with 1,000 invite codes
```

### 7. Start the Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 8. Test the API
Visit: http://localhost:8000/docs

## API Endpoints

### 1. Initiate Signup
```bash
curl -X POST http://localhost:8000/api/v1/signup/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "mobile_number": "+12025551234",
    "invite_code": "your-invite-code-from-invites-txt"
  }'
```

**Response:**
```json
{
  "user_id": "uuid",
  "verification_token": "jwt-token",
  "message": "Verification codes sent. Please verify email and mobile."
}
```

### 2. Verify Email
```bash
curl -X POST http://localhost:8000/api/v1/signup/verify-email \
  -H "Content-Type: application/json" \
  -d '{
    "verification_token": "jwt-from-step-1",
    "code": "123456"
  }'
```

### 3. Verify Mobile
```bash
curl -X POST http://localhost:8000/api/v1/signup/verify-mobile \
  -H "Content-Type: application/json" \
  -d '{
    "verification_token": "jwt-from-step-1",
    "code": "654321"
  }'
```

### 4. Resend Code
```bash
curl -X POST http://localhost:8000/api/v1/signup/resend-code \
  -H "Content-Type: application/json" \
  -d '{
    "verification_token": "jwt-from-step-1",
    "code_type": "email"
  }'
```

## Development

### Run Tests
```bash
pytest tests/ -v
```

### Run Tests with Coverage
```bash
pytest tests/ --cov=app --cov-report=html
```

### Format Code
```bash
black app/ tests/ scripts/
```

### Lint Code
```bash
flake8 app/ tests/ scripts/
```

## SMS Configuration

### Development (Default)
SMS codes are logged to `verification_codes.log` and console.

### Production (Twilio)
1. Sign up at [twilio.com](https://www.twilio.com)
2. Get Account SID, Auth Token, and phone number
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

## Security Notes

### Secrets Management
- **NEVER** commit `.env` file
- Generate new secrets for each environment
- Use environment-specific secrets for production

### Invite Code Security
- 3-layer hashing: Original → PBKDF2 → HMAC-SHA256
- 128-bit entropy minimum
- One-time use only
- Cannot be reversed from database

### Verification Code Security
- 6-digit codes (1 million possibilities)
- Bcrypt hashed in database
- 15-minute expiration
- 3 attempts maximum
- Rate limited resends (3 per 15 minutes)

## Troubleshooting

### Email Not Sending
- Check Gmail App Password is correct
- Ensure 2FA is enabled on Gmail account
- Check SMTP settings in `.env`
- Look for errors in console logs

### SMS Not Sending (Simulated Mode)
- Check `verification_codes.log` file
- Codes are logged to console as well
- For testing, manually enter codes from logs

### Database Connection Issues
- Verify PostgreSQL is running
- Check DATABASE_URL in `.env`
- Ensure database exists: `createdb petcommunity`

### Tests Failing
- Ensure all dependencies installed: `pip install -r requirements.txt`
- Check test database is clean
- Run: `pytest tests/ -v` for detailed output

## Production Deployment

### Before Deploying
1. ✅ Generate new HMAC_PEPPER and JWT_SECRET
2. ✅ Set ENVIRONMENT=production
3. ✅ Configure production database
4. ✅ Set up Twilio for SMS
5. ✅ Use production-grade SMTP (SendGrid, etc.)
6. ✅ Enable HTTPS
7. ✅ Configure CORS properly
8. ✅ Set up monitoring and logging
9. ✅ Back up invite codes securely
10. ✅ Test all endpoints in staging

### Environment Variables Checklist
- [ ] DATABASE_URL (production database)
- [ ] HMAC_PEPPER (new secret)
- [ ] JWT_SECRET (new secret)
- [ ] SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD
- [ ] SMS_PROVIDER=twilio
- [ ] TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER
- [ ] ENVIRONMENT=production

## Support

For issues or questions, refer to:
- API Documentation: http://localhost:8000/docs
- README.md for project overview
- Code comments for implementation details

---

**Built with security, privacy, and pet lovers in mind. 🐾**
