# Testing Guide - Pet Community API

## 🚀 Server is Running!

Your API is now live at:
- **API Base URL**: [https://8000--019a8770-9461-7810-b667-5f0b13398d65.us-east-1-01.gitpod.dev](https://8000--019a8770-9461-7810-b667-5f0b13398d65.us-east-1-01.gitpod.dev)
- **API Documentation**: [https://8000--019a8770-9461-7810-b667-5f0b13398d65.us-east-1-01.gitpod.dev/docs](https://8000--019a8770-9461-7810-b667-5f0b13398d65.us-east-1-01.gitpod.dev/docs)
- **Alternative Docs**: [https://8000--019a8770-9461-7810-b667-5f0b13398d65.us-east-1-01.gitpod.dev/redoc](https://8000--019a8770-9461-7810-b667-5f0b13398d65.us-east-1-01.gitpod.dev/redoc)

---

## 📋 Testing Options

### Option 1: Interactive API Documentation (Recommended)

1. **Open the Swagger UI**: [Click here for API Docs](https://8000--019a8770-9461-7810-b667-5f0b13398d65.us-east-1-01.gitpod.dev/docs)

2. **Get an invite code**:
   ```bash
   head -1 invites.txt
   ```

3. **Test the flow in Swagger**:
   - Click on `POST /api/v1/signup/initiate`
   - Click "Try it out"
   - Fill in the request body with your invite code
   - Click "Execute"
   - Copy the `verification_token` from the response

4. **Check verification codes**:
   ```bash
   tail -2 verification_codes.log
   ```

5. **Continue with email and mobile verification** in Swagger UI

---

### Option 2: HTML Test Page

1. **Open the test page**:
   ```bash
   # In a new terminal
   cd /workspaces/workspaces
   python -m http.server 3000
   ```

2. **Visit**: http://localhost:3000/test_page.html

3. **Follow the on-screen instructions**:
   - Enter email, mobile, and invite code
   - Check `verification_codes.log` for codes
   - Complete the verification flow

---

### Option 3: Command Line Test Script

Run the automated test script:

```bash
./test_api.sh
```

This will:
- Use the first invite code from `invites.txt`
- Create a test user
- Show verification codes
- Complete the full signup flow

---

### Option 4: Manual cURL Commands

#### Step 1: Get an invite code
```bash
INVITE_CODE=$(head -1 invites.txt)
echo "Using invite code: $INVITE_CODE"
```

#### Step 2: Initiate signup
```bash
curl -X POST "http://localhost:8000/api/v1/signup/initiate" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"test@example.com\",
    \"mobile_number\": \"+12025551234\",
    \"invite_code\": \"$INVITE_CODE\"
  }" | python -m json.tool
```

**Save the `verification_token` from the response!**

#### Step 3: Check verification codes
```bash
tail -2 verification_codes.log
```

You'll see something like:
```
[2024-01-15T12:00:00] SMS to +12025551234: Your Pet Community verification code is 123456
```

#### Step 4: Verify email
```bash
TOKEN="your-token-here"
EMAIL_CODE="123456"

curl -X POST "http://localhost:8000/api/v1/signup/verify-email" \
  -H "Content-Type: application/json" \
  -d "{
    \"verification_token\": \"$TOKEN\",
    \"code\": \"$EMAIL_CODE\"
  }" | python -m json.tool
```

#### Step 5: Verify mobile
```bash
MOBILE_CODE="654321"

curl -X POST "http://localhost:8000/api/v1/signup/verify-mobile" \
  -H "Content-Type: application/json" \
  -d "{
    \"verification_token\": \"$TOKEN\",
    \"code\": \"$MOBILE_CODE\"
  }" | python -m json.tool
```

---

## 🧪 Test Scenarios

### ✅ Happy Path
1. Valid invite code → Success
2. Valid email format → Success
3. Valid mobile format → Success
4. Correct verification codes → Success
5. User fully verified → Success

### ❌ Error Cases to Test

#### Invalid Invite Code
```bash
curl -X POST "http://localhost:8000/api/v1/signup/initiate" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "mobile_number": "+12025551234",
    "invite_code": "invalid-code"
  }'
```
**Expected**: `400 Bad Request - Invalid invite code`

#### Duplicate Email
```bash
# Try to signup with same email twice
# Expected: 400 Bad Request - Email already registered
```

#### Wrong Verification Code
```bash
# Use wrong code (e.g., "000000")
# Expected: 400 Bad Request - Invalid verification code
```

#### Expired Token
```bash
# Wait 30 minutes, then try to verify
# Expected: 401 Unauthorized - Invalid or expired verification token
```

#### Too Many Attempts
```bash
# Try wrong code 3 times
# Expected: 400 Bad Request - Maximum verification attempts exceeded
```

---

## 📊 Monitoring

### Check Database
```bash
sqlite3 petcommunity.db "SELECT * FROM users;"
sqlite3 petcommunity.db "SELECT * FROM invite_codes WHERE is_used = 1;"
sqlite3 petcommunity.db "SELECT * FROM verification_codes;"
```

### Check Logs
```bash
# Verification codes
tail -f verification_codes.log

# Server logs (in the terminal running uvicorn)
# Watch for INFO, WARNING, ERROR messages
```

### Check Invite Codes
```bash
# See all invite codes
cat invites.txt

# Count remaining codes
sqlite3 petcommunity.db "SELECT COUNT(*) FROM invite_codes WHERE is_used = 0;"
```

---

## 🔍 API Endpoints Reference

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Health check |
| `/health` | GET | Health status |
| `/docs` | GET | Swagger UI |
| `/redoc` | GET | ReDoc UI |
| `/api/v1/signup/initiate` | POST | Start signup |
| `/api/v1/signup/verify-email` | POST | Verify email |
| `/api/v1/signup/verify-mobile` | POST | Verify mobile |
| `/api/v1/signup/resend-code` | POST | Resend code |

---

## 🐛 Troubleshooting

### Server not responding?
```bash
# Check if server is running
ps aux | grep uvicorn

# Restart server
pkill -f uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Can't find verification codes?
```bash
# Check the log file
cat verification_codes.log

# Or watch in real-time
tail -f verification_codes.log
```

### Database issues?
```bash
# Reset database
rm petcommunity.db
python -c "from app.database import init_db; init_db()"
python scripts/generate_invites.py --count 10
```

### CORS errors in browser?
The API has CORS enabled for all origins in development. If you still see errors, check the browser console for details.

---

## 📈 Performance Testing

### Load Test with Apache Bench
```bash
# Install ab if needed
sudo apt-get install apache-bench

# Test health endpoint
ab -n 1000 -c 10 http://localhost:8000/health

# Test signup endpoint (requires valid invite codes)
```

### Stress Test
```bash
# Generate more invite codes
python scripts/generate_invites.py --count 1000

# Run multiple signups in parallel
for i in {1..10}; do
  ./test_api.sh &
done
```

---

## ✨ Next Steps

1. **Explore the API**: Visit [/docs](https://8000--019a8770-9461-7810-b667-5f0b13398d65.us-east-1-01.gitpod.dev/docs)
2. **Test all endpoints**: Try happy paths and error cases
3. **Check the logs**: Monitor `verification_codes.log`
4. **Review the code**: Understand the security implementation
5. **Plan next features**: Authentication, pet profiles, etc.

---

## 🎉 Success Criteria

- [ ] Successfully initiate signup with valid invite code
- [ ] Receive verification codes (check logs)
- [ ] Verify email successfully
- [ ] Verify mobile successfully
- [ ] See completed user in database
- [ ] Test error cases (invalid codes, duplicates)
- [ ] Review API documentation
- [ ] Understand the security flow

---

**Happy Testing! 🐾**

If you encounter any issues, check:
1. Server logs (terminal running uvicorn)
2. verification_codes.log
3. Database: `sqlite3 petcommunity.db`
4. API docs: [/docs](https://8000--019a8770-9461-7810-b667-5f0b13398d65.us-east-1-01.gitpod.dev/docs)
