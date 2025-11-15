# 🐾 Pet Community - Start Here!

## 🚀 Quick Start (2 Steps)

### Step 1: Start the Server

Open a terminal and run:

```bash
cd /workspaces/workspaces
python run_server.py
```

You should see:
```
🐾 Pet Community - Starting Server
📍 Server will be available at:
   - Web Interface: http://localhost:8000/
   - API Docs: http://localhost:8000/docs
```

### Step 2: Open the Website

**Option A: In Gitpod**
- Click the "Open Browser" button that appears
- Or go to: Ports tab → Click the URL for port 8000

**Option B: Local URL**
- Open: http://localhost:8000/

---

## 🎯 Test the Signup Flow

### 1. Get an Invite Code

In a **new terminal** (keep the server running):

```bash
cd /workspaces/workspaces
head -1 invites.txt
```

Copy the code that appears. Example:
```
8hk9wiJwTb8s5Sv565UIhhLyMEiAWtkL
```

### 2. Fill Out the Form

On the website:
1. **Email**: Enter any email (e.g., `yourname@example.com`)
2. **Mobile**: Enter format `+12025551234` (must start with +)
3. **Invite Code**: Paste the code from Step 1
4. Click **"Get Started"**

### 3. Get Verification Codes

In your terminal, run:

```bash
tail -2 verification_codes.log
```

You'll see something like:
```
[2025-11-15T12:00:00] EMAIL to yourname@example.com: Your Pet Community verification code is 123456
[2025-11-15T12:00:00] SMS to +12025551234: Your Pet Community verification code is 654321
```

### 4. Complete Verification

1. **Email Code**: Enter the 6-digit code from the EMAIL line
2. Click **"Verify Email"**
3. **Mobile Code**: Enter the 6-digit code from the SMS line  
4. Click **"Verify Phone"**

### 5. Success! 🎉

You should see:
```
🎉 Welcome to Pet Community!
Your account has been successfully created and verified.
```

---

## 📋 Available Invite Codes

You have **10 invite codes** in `invites.txt`:

```bash
# View all codes
cat invites.txt

# Use different codes for testing
sed -n '3p' invites.txt  # Get 3rd code
sed -n '4p' invites.txt  # Get 4th code
```

---

## 🔍 Monitoring & Debugging

### Watch Verification Codes in Real-Time

```bash
tail -f verification_codes.log
```

### Check Database

```bash
# See all users
sqlite3 petcommunity.db "SELECT email, mobile_number, email_verified, mobile_verified FROM users;"

# Count users
sqlite3 petcommunity.db "SELECT COUNT(*) FROM users;"

# See used invite codes
sqlite3 petcommunity.db "SELECT COUNT(*) FROM invite_codes WHERE is_used = 1;"
```

### Server Logs

The server terminal shows all API requests and responses in real-time.

---

## 🎨 What You're Testing

### The Website Features:
- ✅ Beautiful, responsive UI
- ✅ 3-step signup process
- ✅ Real-time validation
- ✅ Loading states and animations
- ✅ Error handling
- ✅ Success confirmation

### The Backend Features:
- ✅ Secure invite code validation
- ✅ Email verification
- ✅ SMS verification (simulated)
- ✅ Rate limiting
- ✅ Database storage
- ✅ JWT tokens

---

## 🐛 Troubleshooting

### "Service Unavailable" or "Cannot connect"

**Solution**: Restart the server

```bash
# Stop the server (Ctrl+C in the server terminal)
# Then restart:
python run_server.py
```

### "Invite code has already been used"

**Solution**: Use a different invite code

```bash
# Get the next unused code
sed -n '3p' invites.txt
```

### "Can't see verification codes"

**Solution**: Check the log file

```bash
# View all codes
cat verification_codes.log

# Or watch in real-time
tail -f verification_codes.log
```

### "Invalid mobile number format"

**Solution**: Use international format

```
✅ Correct: +12025551234
❌ Wrong: 202-555-1234
❌ Wrong: (202) 555-1234
```

---

## 📚 Additional Resources

### API Documentation
Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Test with cURL

```bash
# Get an invite code
INVITE=$(head -1 invites.txt)

# Initiate signup
curl -X POST http://localhost:8000/api/v1/signup/initiate \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"test@example.com\",
    \"mobile_number\": \"+12025551234\",
    \"invite_code\": \"$INVITE\"
  }"
```

### Generate More Invite Codes

```bash
python scripts/generate_invites.py --count 100
```

---

## 🎯 Success Checklist

- [ ] Server is running (`python run_server.py`)
- [ ] Website loads at http://localhost:8000/
- [ ] Got an invite code from `invites.txt`
- [ ] Filled out the signup form
- [ ] Received verification codes in `verification_codes.log`
- [ ] Verified email successfully
- [ ] Verified mobile successfully
- [ ] Saw success message with user details

---

## 🎉 What's Next?

Once you've successfully signed up a user:

1. **Try error cases**:
   - Use an invalid invite code
   - Try the same email twice
   - Enter wrong verification codes

2. **Test the API directly**:
   - Visit http://localhost:8000/docs
   - Try all endpoints interactively

3. **Check the database**:
   - See your user data
   - Verify codes are hashed
   - Check invite codes are marked as used

4. **Plan next features**:
   - Login system
   - Pet profiles
   - Social features

---

## 💡 Pro Tips

- **Keep the server running** in one terminal
- **Use a second terminal** for commands
- **Watch the logs** to see what's happening
- **Each invite code** can only be used once
- **Verification codes** expire after 15 minutes
- **You get 3 attempts** per verification code

---

**Ready to test? Run `python run_server.py` and open http://localhost:8000/ 🐾**
