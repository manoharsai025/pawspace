# 🔧 PawSpace - Troubleshooting Guide

## Common Issues & Solutions

### ❌ 422 Unprocessable Entity Error

**Problem**: Getting 422 error when trying to sign up.

**Causes**:
1. Invalid phone number format
2. Invalid email format
3. Missing required fields

**Solutions**:

#### Phone Number Format
✅ **Correct formats**:
```
+12025551234    (US)
+447911123456   (UK)
+33612345678    (France)
+61412345678    (Australia)
```

❌ **Incorrect formats**:
```
1234567890      (Missing +)
202-555-1234    (Has dashes)
(202) 555-1234  (Has parentheses)
+1 202 555 1234 (Has spaces)
```

**Fix**: Always use format `+[country code][number]` with no spaces or special characters.

The frontend now:
- Auto-adds `+` if you forget it
- Validates format before sending
- Shows helpful error messages

#### Email Format
✅ **Correct**: `user@example.com`
❌ **Incorrect**: `user@example`, `@example.com`, `user.example.com`

---

### 🔐 Login Issues

#### "Invalid email or password"
**Causes**:
1. Wrong email or password
2. Account not verified
3. Password not set

**Solutions**:
1. Double-check your credentials
2. Complete email + mobile verification
3. Make sure you completed the password step during signup

#### "Please complete signup process first"
**Cause**: You didn't set a password during signup.

**Solution**: 
- The new signup flow has 4 steps (not 3)
- Step 4 is creating your password
- Complete all 4 steps before trying to login

---

### 📱 Phone Verification Issues

#### "Can't see verification codes"
**Solution**:
```bash
# Check the log file
tail -f verification_codes.log

# Or view all codes
cat verification_codes.log
```

#### "Code expired"
**Cause**: Codes expire after 15 minutes.

**Solution**: Click "Resend Code" button.

#### "Maximum attempts exceeded"
**Cause**: You entered wrong code 3 times.

**Solution**: Click "Resend Code" to get a new code.

---

### 🚪 Session/Logout Issues

#### "Redirected to login when accessing dashboard"
**Cause**: Not logged in or token expired.

**Solution**:
1. Login at `/static/login.html`
2. Tokens last 30 days
3. After 30 days, you need to login again

#### "Can't logout"
**Solution**:
1. Click user avatar (top right)
2. Click "Logout" in menu
3. Confirm logout
4. If stuck, clear browser data:
   ```javascript
   // In browser console:
   localStorage.clear();
   location.reload();
   ```

---

### 🐾 Pet Profile Issues

#### "Can't upload photo"
**Cause**: File too large or wrong format.

**Solution**:
- Use JPG, PNG, or GIF
- Keep under 5MB
- Or skip photo for now

#### "Redirected to dashboard without creating pet"
**Cause**: You clicked "Skip for Now".

**Solution**: That's normal! You can create pet profiles later.

---

### 🔄 Server Issues

#### "Service Unavailable" or "Cannot connect"
**Solution**:
```bash
# Restart the server
cd /workspaces/workspaces
python run_server.py
```

#### "Port already in use"
**Solution**:
```bash
# Kill existing process
lsof -ti:8000 | xargs kill -9

# Then restart
python run_server.py
```

---

### 📊 Database Issues

#### "Invite code already used"
**Solution**:
```bash
# Get a new invite code
sed -n '2p' invites.txt  # Get 2nd code
sed -n '3p' invites.txt  # Get 3rd code
# etc.
```

#### "Email already registered"
**Cause**: You already have an account.

**Solution**: Use the login page instead of signup.

#### "Reset database"
**Solution**:
```bash
# Delete database
rm petcommunity.db

# Reinitialize
python -c "from app.database import init_db; init_db()"

# Generate new invite codes
python scripts/generate_invites.py --count 10
```

---

### 🌐 Browser Issues

#### "Animations not working"
**Solution**: Use Chrome, Firefox, or Safari (latest versions).

#### "Page looks broken"
**Solution**:
1. Clear browser cache (Ctrl+Shift+Delete)
2. Hard refresh (Ctrl+Shift+R)
3. Try incognito/private mode

#### "Can't see confetti"
**Solution**: That's okay! It's just a visual effect. Your signup still worked.

---

### 🔍 Debugging Tips

#### Check Server Logs
```bash
# Server logs show all requests
# Look for errors in the terminal running python run_server.py
```

#### Check Browser Console
```
1. Press F12
2. Go to Console tab
3. Look for red errors
4. Share error messages if asking for help
```

#### Check Network Tab
```
1. Press F12
2. Go to Network tab
3. Try the action again
4. Look for failed requests (red)
5. Click on failed request to see details
```

#### Test API Directly
```bash
# Test signup endpoint
curl -X POST http://localhost:8000/api/v1/signup/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "mobile_number": "+12025551234",
    "invite_code": "your-code-here"
  }'
```

---

### 📝 Common Error Messages

| Error | Meaning | Solution |
|-------|---------|----------|
| 422 Unprocessable Entity | Invalid data format | Check phone/email format |
| 400 Bad Request | Invalid invite code | Use valid code from invites.txt |
| 401 Unauthorized | Not logged in | Login first |
| 403 Forbidden | Not verified | Complete verification |
| 404 Not Found | Wrong URL | Check URL spelling |
| 500 Internal Server Error | Server problem | Check server logs |

---

### 🆘 Still Having Issues?

1. **Check all the above solutions**
2. **Look at server logs** (terminal running server)
3. **Check browser console** (F12 → Console)
4. **Try in incognito mode** (rules out cache issues)
5. **Restart server** (fixes most issues)
6. **Clear browser data** (localStorage, cookies)

---

### ✅ Quick Fixes Checklist

- [ ] Phone number starts with `+`
- [ ] Phone number has no spaces or dashes
- [ ] Email is valid format
- [ ] Invite code is from invites.txt
- [ ] Server is running
- [ ] Browser is up to date
- [ ] Tried hard refresh (Ctrl+Shift+R)
- [ ] Checked verification_codes.log for codes
- [ ] Completed all 4 signup steps
- [ ] Set password in step 4

---

**Most issues are fixed by:**
1. Using correct phone format: `+12025551234`
2. Restarting the server
3. Clearing browser cache

**🐾 Happy troubleshooting!**
