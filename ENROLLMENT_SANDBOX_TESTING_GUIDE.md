# Complete Guide: Enroll Students & Test Payments in Sandbox Mode

## Quick Start - What You Need

To enroll a student and test payment in **Kenya**, **Zimbabwe**, or **South Africa** using sandbox mode, you need:

### ✅ Prerequisites Checklist

1. **Backend Running**
   ```bash
   cd /home/tk/lms-prod/backend
   source venv/bin/activate
   python manage.py runserver
   ```

2. **Frontend Running**
   ```bash
   cd /home/tk/lms-prod/frontend
   flutter run -d chrome
   ```

3. **Sandbox Mode Enabled** (`.env` file)
   ```bash
   PAYMENT_SANDBOX_MODE=True
   PAYMENT_TEST_MODE=True
   
   # M-Pesa (Kenya)
   MPESA_SANDBOX=True
   MPESA_CONSUMER_KEY=your_test_key
   MPESA_CONSUMER_SECRET=your_test_secret
   
   # Paynow (Zimbabwe)
   PAYNOW_SANDBOX=True
   PAYNOW_INTEGRATION_ID=your_test_id
   PAYNOW_INTEGRATION_KEY=your_test_key
   
   # PayFast (South Africa)
   PAYFAST_SANDBOX=True
   PAYFAST_MERCHANT_ID=your_test_id
   PAYFAST_MERCHANT_KEY=your_test_key
   ```

4. **GeoLite2 Database** (for IP detection)
   ```bash
   # Download to backend directory
   cd /home/tk/lms-prod/backend
   wget https://git.io/GeoLite2-Country.mmdb
   ```

---

## 🇰🇪 KENYA - Enroll & Test Payment

### Course Amount
- **Masterclass**: KES 5,000 - 15,000
- **Learnership**: KES 50,000 - 150,000
- **Industry Training**: KES 30,000 - 80,000
- **Custom Course**: KES 3,000 - 10,000 per course

### Step-by-Step Enrollment

#### Step 1: Select Course
1. Go to `http://localhost:8000` or `https://www.hosiacademy.africa/`
2. Browse courses or use direct link to a masterclass/learnership
3. Click **"Enroll Now"** button

#### Step 2: Fill Enrollment Form
**Personal Information:**
```
Full Name: John Kamau
Email: john.kamau@test.com
Phone: +254708374166
ID Number: 12345678
Date of Birth: 1990-05-15
Gender: Male
Address: 123 Moi Avenue
City: Nairobi
Country: Kenya
```

#### Step 3: Select Payment Method
Choose **M-Pesa** (Mobile Money) or **Card Payment**

#### Step 4: Sandbox Test Credentials

**Option A: M-Pesa (Recommended)**
```
Phone Number: +254708374166  ← Use this EXACT number
Amount: KES 1,000 (test amount)
PIN: 1234  ← Enter on phone simulator
```

**What Happens:**
1. STK Push sent to test phone
2. Enter PIN `1234` on simulator
3. Payment succeeds instantly
4. Enrollment confirmed

**Option B: Card Payment (via Flutterwave/Paystack)**
```
Card Number: 5531 8866 5214 2950
CVV: 577
Expiry: 09/2032
PIN/OTP: 12345
```

#### Step 5: Verify Enrollment
Check success page shows:
- ✅ Payment Successful
- ✅ Enrollment Confirmed
- ✅ Reference: `ENR-XXXXXXXX`

### Test via API (Alternative)

```bash
# 1. Get available providers for Kenya
curl "http://localhost:8000/api/v1/payments/providers/?country=KE&amount=1000&currency=KES"

# 2. Initiate payment
curl -X POST "http://localhost:8000/api/v1/payments/initiate/" \
  -H "Content-Type: application/json" \
  -d '{
    "program_id": 1,
    "type": "masterclass",
    "amount": 1000,
    "currency": "KES",
    "country": "KE",
    "provider": "mpesa",
    "metadata": {
      "individual_details": {
        "email": "john.kamau@test.com",
        "full_name": "John Kamau",
        "phone": "+254708374166"
      }
    }
  }'

# 3. Simulate payment success (sandbox only)
curl -X POST "http://localhost:8000/api/payments/simulate-success/{transaction_id}/"
```

---

## 🇿🇼 ZIMBABWE - Enroll & Test Payment

### Course Amount
- **Masterclass**: USD 50 - 150
- **Learnership**: USD 500 - 1,500
- **Industry Training**: USD 300 - 800
- **Custom Course**: USD 30 - 100 per course

### Step-by-Step Enrollment

#### Step 1: Select Course
Same as Kenya - browse and select course

#### Step 2: Fill Enrollment Form
**Personal Information:**
```
Full Name: Tinashe Moyo
Email: tinashe.moyo@test.com
Phone: +263771234567
ID Number: ZW123456A
Date of Birth: 1992-08-20
Gender: Female
Address: 45 Samora Machel Avenue
City: Harare
Country: Zimbabwe
```

#### Step 3: Select Payment Method
Choose **EcoCash** (Mobile Money) or **Cash at Office**

#### Step 4: Sandbox Test Credentials

**Option A: EcoCash via Paynow**
```
Phone Number: +263771234567  ← Use this EXACT number
Amount: USD 10 (test amount)
PIN: 1234  ← Enter on Paynow sandbox
```

**What Happens:**
1. Redirected to Paynow sandbox
2. Select EcoCash
3. Enter phone number
4. Enter PIN `1234`
5. Payment succeeds

**Option B: Cash at Office**
```
1. Select "Cash / In-Person Payment"
2. Read comprehensive instructions
3. Click "I'll Visit Office"
4. Receive reference: `PROV20260309XXXXX`
5. Provisional enrollment created (expires in 14 days)
```

**Option C: Card Payment (via Flutterwave)**
```
Card Number: 4543 4740 0157 3969
CVV: 577
Expiry: 09/2026
OTP: 12345
```

#### Step 5: Verify Enrollment
- For digital payments: Immediate confirmation
- For cash: Provisional status with reference code

### Test via API

```bash
# 1. Get providers for Zimbabwe
curl "http://localhost:8000/api/v1/payments/providers/?country=ZW&amount=10&currency=USD"

# 2. Initiate Paynow payment
curl -X POST "http://localhost:8000/api/v1/payments/initiate/" \
  -H "Content-Type: application/json" \
  -d '{
    "program_id": 1,
    "type": "masterclass",
    "amount": 10,
    "currency": "USD",
    "country": "ZW",
    "provider": "paynow",
    "metadata": {
      "individual_details": {
        "email": "tinashe.moyo@test.com",
        "full_name": "Tinashe Moyo",
        "phone": "+263771234567"
      }
    }
  }'

# 3. Test Paynow webhook
curl -X POST "http://localhost:8000/api/payments/webhooks/paynow/" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "Success",
    "reference": "TEST123456",
    "amount": 10.00,
    "currency": "USD"
  }'
```

---

## 🇿🇦 SOUTH AFRICA - Enroll & Test Payment

### Course Amount
- **Masterclass**: ZAR 1,000 - 3,000
- **Learnership**: ZAR 10,000 - 30,000
- **Industry Training**: ZAR 5,000 - 15,000
- **Custom Course**: ZAR 500 - 2,000 per course

### Step-by-Step Enrollment

#### Step 1: Select Course
Same as above

#### Step 2: Fill Enrollment Form
**Personal Information:**
```
Full Name: Thabo Mbeki
Email: thabo.mbeki@test.com
Phone: +27123456789
ID Number: 9001015000080
Date of Birth: 1990-01-01
Gender: Male
Address: 789 Nelson Mandela Boulevard
City: Johannesburg
Province: Gauteng
Country: South Africa
```

#### Step 3: Select Payment Method
Choose **PayFast**, **Yoco**, **Ozow** (Instant EFT), or **SnapScan**

#### Step 4: Sandbox Test Credentials

**Option A: PayFast (Card Payment)**
```
Sandbox URL: https://sandbox.payfast.co.za/
Test Card: Use any valid test card
Amount: ZAR 100 (test amount)
```

**Option B: Yoco (Card Payment)**
```
Card Number: 4111 1111 1111 1111
CVV: 123
Expiry: 12/2030
```

**Option C: Ozow (Instant EFT)**
```
Bank: Standard Bank
Username: testuser
Password: testpass
OTP: 123456
```

**Option D: Cash at Office**
```
1. Select "Cash / In-Person Payment"
2. Read instructions for South Africa
3. Click "I'll Visit Office"
4. Receive reference code
5. Pay at Johannesburg office
```

#### Step 5: Verify Enrollment
Same as other countries

### Test via API

```bash
# 1. Get providers for South Africa
curl "http://localhost:8000/api/v1/payments/providers/?country=ZA&amount=100&currency=ZAR"

# 2. Initiate PayFast payment
curl -X POST "http://localhost:8000/api/v1/payments/initiate/" \
  -H "Content-Type: application/json" \
  -d '{
    "program_id": 1,
    "type": "masterclass",
    "amount": 100,
    "currency": "ZAR",
    "country": "ZA",
    "provider": "payfast",
    "metadata": {
      "individual_details": {
        "email": "thabo.mbeki@test.com",
        "full_name": "Thabo Mbeki",
        "phone": "+27123456789"
      }
    }
  }'
```

---

## 🧪 Run Sandbox Tests via Management Command

### List All Available Tests
```bash
cd /home/tk/lms-prod/backend
source venv/bin/activate

python manage.py test_payment_sandbox --list
```

### Test Specific Providers

**Kenya (M-Pesa):**
```bash
python manage.py test_payment_sandbox --provider=mpesa --country=KE
```

**Zimbabwe (Paynow):**
```bash
python manage.py test_payment_sandbox --provider=paynow --country=ZW
```

**South Africa (PayFast):**
```bash
python manage.py test_payment_sandbox --provider=payfast --country=ZA
```

**Pan-African (Flutterwave):**
```bash
python manage.py test_payment_sandbox --provider=flutterwave
```

---

## 📊 Payment Provider Summary Table

| Country | Currency | Primary Provider | Test Phone/Card | Test Amount |
|---------|----------|-----------------|-----------------|-------------|
| **Kenya** | KES | M-Pesa | `+254708374166` | 1,000 KES |
| **Zimbabwe** | USD | Paynow/EcoCash | `+263771234567` | 10 USD |
| **South Africa** | ZAR | PayFast/Yoco | `4111 1111 1111 1111` | 100 ZAR |

---

## 🔍 Verify Enrollment in Database

### Check Provisional Enrollments
```bash
cd /home/tk/lms-prod/backend
source venv/bin/activate
python manage.py shell
```

```python
from apps.enrollments.models import ProvisionalEnrollment

# Get all provisional enrollments
enrollments = ProvisionalEnrollment.objects.all()

# Get by reference code
enrollment = ProvisionalEnrollment.objects.get(reference_code='PROV20260309XXXXX')

print(f"Status: {enrollment.status}")
print(f"Amount: {enrollment.final_amount}")
print(f"Expires: {enrollment.expires_at}")
```

### Check Payment Transactions
```python
from apps.payments.models import PaymentTransaction

# Get successful transactions
transactions = PaymentTransaction.objects.filter(status='successful')

# Get by provider
mpesa_txns = PaymentTransaction.objects.filter(provider='mpesa')

for txn in transactions:
    print(f"{txn.provider_reference}: {txn.amount} {txn.currency} - {txn.status}")
```

---

## 🎯 Complete Test Scenarios

### Scenario 1: Kenya - M-Pesa Success
```
1. Student: John Kamau
2. Course: AI Strategy Masterclass
3. Amount: KES 5,000
4. Payment: M-Pesa
5. Phone: +254708374166
6. PIN: 1234
7. Result: ✅ Enrollment Confirmed
```

### Scenario 2: Zimbabwe - Cash Payment
```
1. Student: Tinashe Moyo
2. Course: Data Science Learnership
3. Amount: USD 1,000
4. Payment: Cash at Office
5. Result: ⏳ Provisional Enrollment (PROV-XXXXX)
6. Next: Visit Harare office within 14 days
```

### Scenario 3: South Africa - Card Payment
```
1. Student: Thabo Mbeki
2. Course: Python Industry Training
3. Amount: ZAR 5,000
4. Payment: Yoco Card
5. Card: 4111 1111 1111 1111
6. Result: ✅ Enrollment Confirmed
```

---

## 🐛 Troubleshooting

### Issue: "No payment providers available"
**Solution:**
```bash
# Run country provider seeding
python manage.py seed_country_providers

# Check GeoLite2 database exists
ls -lh /home/tk/lms-prod/backend/GeoLite2-Country.mmdb
```

### Issue: "Payment failed - invalid credentials"
**Solution:**
- Verify sandbox mode is enabled in `.env`
- Check test API keys are set
- Use EXACT test phone numbers/card numbers

### Issue: "Webhook not received"
**Solution:**
```bash
# For local testing, use ngrok
ngrok http 8000

# Update webhook URL in provider dashboard to:
# https://YOUR_NGROK_ID.ngrok.io/api/payments/webhooks/{provider}/
```

### Issue: "Provisional enrollment expired"
**Solution:**
```python
# Extend expiry in Django shell
from apps.enrollments.models import ProvisionalEnrollment
from django.utils import timezone
from datetime import timedelta

enrollment = ProvisionalEnrollment.objects.get(reference_code='PROV...')
enrollment.expires_at = timezone.now() + timedelta(days=14)
enrollment.save()
```

---

## 📧 Email/SMS Notifications

### Check Email Sent
```python
from django.core.mail import outbox

# In test environment
print(outbox)  # Shows all emails sent during test
```

### Check SMS Sent
```bash
# View SMS logs
tail -f /home/tk/lms-prod/backend/logs/sms.log
```

---

## ✅ Final Checklist

Before declaring enrollment system working:

- [ ] Can enroll student from Kenya with M-Pesa
- [ ] Can enroll student from Zimbabwe with EcoCash
- [ ] Can enroll student from South Africa with Card
- [ ] Cash payment creates provisional enrollment
- [ ] Payment webhooks update transaction status
- [ ] Enrollment confirmation email sent
- [ ] SMS notification sent
- [ ] Database records created correctly
- [ ] Admin dashboard shows enrollment
- [ ] Student can access course after payment

---

## 📞 Support Contacts

**Technical Issues:**
- Check logs: `/home/tk/lms-prod/backend/logs/`
- Django admin: `http://localhost:8000/admin/`
- Payment logs: Admin → Payments → Transactions

**Provider Support:**
- M-Pesa: developers@safaricom.co.ke
- Paynow: support@paynow.co.zw
- PayFast: support@payfast.co.za
- Flutterwave: support@flutterwave.com

---

**Last Updated:** March 9, 2026  
**Status:** ✅ Ready for Testing  
**Sandbox Mode:** ENABLED
