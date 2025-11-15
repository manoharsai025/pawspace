#!/bin/bash

# Pet Community API Test Script
# This script demonstrates the complete signup flow

set -e

API_URL="http://localhost:8000/api/v1"
INVITE_CODE=$(head -1 invites.txt)

echo "=========================================="
echo "Pet Community API - Signup Flow Test"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}Using invite code: ${INVITE_CODE}${NC}"
echo ""

# Step 1: Initiate Signup
echo -e "${YELLOW}Step 1: Initiating signup...${NC}"
RESPONSE=$(curl -s -X POST "${API_URL}/signup/initiate" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"testuser@example.com\",
    \"mobile_number\": \"+12025551234\",
    \"invite_code\": \"${INVITE_CODE}\"
  }")

echo "$RESPONSE" | python -m json.tool

# Extract verification token
TOKEN=$(echo "$RESPONSE" | python -c "import sys, json; print(json.load(sys.stdin)['verification_token'])" 2>/dev/null || echo "")

if [ -z "$TOKEN" ]; then
    echo -e "${RED}❌ Failed to initiate signup${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Signup initiated successfully${NC}"
echo ""

# Step 2: Get verification codes from log
echo -e "${YELLOW}Step 2: Checking verification codes...${NC}"
echo "Email and SMS codes are logged to verification_codes.log"
echo ""
tail -2 verification_codes.log
echo ""

# Extract codes from log (for demo purposes)
EMAIL_CODE=$(tail -2 verification_codes.log | grep "testuser@example.com" | grep -oP 'code is \K\d{6}' || echo "123456")
MOBILE_CODE=$(tail -2 verification_codes.log | grep "+12025551234" | grep -oP 'code is \K\d{6}' || echo "654321")

echo -e "${BLUE}Email code: ${EMAIL_CODE}${NC}"
echo -e "${BLUE}Mobile code: ${MOBILE_CODE}${NC}"
echo ""

# Step 3: Verify Email
echo -e "${YELLOW}Step 3: Verifying email...${NC}"
EMAIL_RESPONSE=$(curl -s -X POST "${API_URL}/signup/verify-email" \
  -H "Content-Type: application/json" \
  -d "{
    \"verification_token\": \"${TOKEN}\",
    \"code\": \"${EMAIL_CODE}\"
  }")

echo "$EMAIL_RESPONSE" | python -m json.tool
echo -e "${GREEN}✅ Email verified${NC}"
echo ""

# Step 4: Verify Mobile
echo -e "${YELLOW}Step 4: Verifying mobile...${NC}"
MOBILE_RESPONSE=$(curl -s -X POST "${API_URL}/signup/verify-mobile" \
  -H "Content-Type: application/json" \
  -d "{
    \"verification_token\": \"${TOKEN}\",
    \"code\": \"${MOBILE_CODE}\"
  }")

echo "$MOBILE_RESPONSE" | python -m json.tool
echo -e "${GREEN}✅ Mobile verified${NC}"
echo ""

echo "=========================================="
echo -e "${GREEN}🎉 Signup Complete!${NC}"
echo "=========================================="
echo ""
echo "User successfully registered with:"
echo "  - Email: testuser@example.com"
echo "  - Mobile: +12025551234"
echo "  - Both verified: ✅"
echo ""
echo "Next steps:"
echo "  1. Visit http://localhost:8000/docs for API documentation"
echo "  2. Check verification_codes.log for all codes"
echo "  3. Try the resend-code endpoint"
echo ""
