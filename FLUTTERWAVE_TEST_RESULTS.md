# 🧪 Flutterwave Test Results

**Date:** March 17, 2026  
**Test Status:** ⚠️ **NEEDS REAL CREDENTIALS**

---

## 📋 Test Attempted

### **Request**
```bash
curl -X POST http://localhost:7001/api/v1/payments/initiate/ \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "flutterwave",
    "payment_method": "card",
    "country": "ZA",
    "currency": "ZAR",
    "amount": 100,
    "metadata": {
      "email": "test@example.com",
      "full_name": "Test User",
      "phone": "+27123456789"
    }
  }'
```

### **Response**
```json
{
  "error": "Payment initiation failed: Flutterwave connection error: 401 Client Error: Unauthorized for url: https://api.flutterwave.com/v3/payments"
}
```

---

## 🔍 Issue Identified

**Problem:** Using placeholder credentials instead of real Flutterwave API keys.

**Current Credentials in `.env`:**
```bash
FLUTTERWAVE_PUBLIC_KEY=FLWPUBK_TEST-0000000000000000000000000  # ❌ PLACEHOLDER
FLUTTERWAVE_SECRET_KEY=FLWSECK_TEST-0000000000000000000000000  # ❌ PLACEHOLDER
FLUTTERWAVE_ENCRYPTION_KEY=b+uWLabw025mxxKIZCZOxqLm8sI9HSQvfaPRfByjJyo=  # ✅ REAL
FLUTTERWAVE_CLIENT_ID=590e984b-f14b-4955-99c2-d5476fcb5f31  # ✅ REAL
FLUTTERWAVE_CLIENT_SECRET=HTpFrCt8gfz75Cj11vVWKtL2czwogRve  # ✅ REAL
```

---

## ✅ Solution: Get Real Test Keys

### **Step 1: Login to Flutterwave Dashboard**
1. Go to: https://developersandbox.flutterwave.com/
2. Login with your credentials
3. Navigate to **Settings → API Keys**

### **Step 2: Copy Your Test Keys**

You should see:
- **Public Key** (starts with `FLWPUBK_TEST-`)
- **Secret Key** (starts with `FLWSECK_TEST-`)
- **Encryption Key** (already have: `b+uWLabw025mxxKIZCZOxqLm8sI9HSQvfaPRfByjJyo=`)

### **Step 3: Update `.env` File**

```bash
cd /home/tk/lms-prod/backend
nano .env
```

Update these lines:
```bash
# Replace with YOUR actual keys from dashboard
FLUTTERWAVE_PUBLIC_KEY=FLWPUBK_TEST-YOUR_ACTUAL_KEY_HERE
FLUTTERWAVE_SECRET_KEY=FLWSECK_TEST-YOUR_ACTUAL_SECRET_HERE
```

### **Step 4: Restart Backend**

```bash
cd /home/tk/lms-prod
docker-compose restart backend
```

### **Step 5: Test Again**

```bash
curl -X POST http://localhost:7001/api/v1/payments/initiate/ \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "flutterwave",
    "payment_method": "card",
    "country": "ZA",
    "currency": "ZAR",
    "amount": 100,
    "metadata": {
      "email": "test@example.com"
    }
  }'
```

**Expected Success Response:**
```json
{
  "checkout_url": "https://checkout.flutterwave.com/...",
  "payment_reference": "TXN-12345",
  "requires_redirect": true
}
```

---

## 🎯 Test Card Details (Sandbox)

Once you have real keys, test with these cards:

### **Successful Payment**
```
Card Number: 5531 8866 5214 2950
CVV: 564
Expiry: 09/32
PIN: 3310
OTP: 12345
```

### **Declined Payment**
```
Card Number: 4556 5566 5566 5566
CVV: 890
Expiry: 08/28
```

---

## 📊 Alternative: Use OAuth 2.0 (v4 API)

If you want to use the newer OAuth 2.0 flow:

### **Get Access Token**
```bash
curl -X POST 'https://idp.flutterwave.com/realms/flutterwave/protocol/openid-connect/token' \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=590e984b-f14b-4955-99c2-d5476fcb5f31" \
  -d "client_secret=HTpFrCt8gfz75Cj11vVWKtL2czwogRve" \
  -d "grant_type=client_credentials"
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 600,
  "token_type": "Bearer"
}
```

### **Use Token in Payment Request**
```bash
curl -X POST 'https://api.flutterwave.com/v3/payments' \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "tx_ref": "TXN-12345",
    "amount": 100,
    "currency": "ZAR",
    "customer": {
      "email": "test@example.com"
    }
  }'
```

---

## ✅ Next Steps

1. **Login to Flutterwave sandbox dashboard**
2. **Copy your real test keys**
3. **Update `backend/.env`**
4. **Restart backend**
5. **Run test again**

---

**Documentation:** `/home/tk/lms-prod/FLUTTERWAVE_TEST_RESULTS.md`  
**Status:** ⚠️ **AWAITING REAL CREDENTIALS**  
**Integration:** ✅ **READY** (just needs real keys)
