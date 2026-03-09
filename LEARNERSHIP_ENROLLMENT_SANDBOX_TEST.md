# 🎓 Learnership Enrollment - End-to-End Sandbox Testing Guide

## Overview

This guide provides comprehensive end-to-end testing for the **Learnership Enrollment Pathway** with special emphasis on payment sandbox testing across Kenya, Zimbabwe, and South Africa.

---

## 📋 Test Scenarios Overview

### Test Matrix

| Scenario | Country | Payment Method | Test Credentials | Expected Result |
|----------|---------|----------------|------------------|-----------------|
| **1** | 🇰🇪 Kenya | M-Pesa | `+254708374166`, PIN: `1234` | ✅ Enrollment Confirmed |
| **2** | 🇰🇪 Kenya | Cash at Office | N/A | ⏳ Provisional (14 days) |
| **3** | 🇿🇼 Zimbabwe | EcoCash | `+263771234567`, PIN: `1234` | ✅ Enrollment Confirmed |
| **4** | 🇿🇼 Zimbabwe | Cash at Office | N/A | ⏳ Provisional (14 days) |
| **5** | 🇿🇦 South Africa | Yoco Card | `4111 1111 1111 1111` | ✅ Enrollment Confirmed |
| **6** | 🇿🇦 South Africa | Cash at Office | N/A | ⏳ Provisional (14 days) |
| **7** | 🌍 Any | Flutterwave Card | `5531 8866 5214 2950` | ✅ Enrollment Confirmed |

---

## 🚀 Pre-Test Setup

### 1. Verify Backend is Running
```bash
cd /home/tk/lms-prod/backend
source venv/bin/activate
python manage.py runserver
```

### 2. Verify Frontend is Running
```bash
cd /home/tk/lms-prod/frontend
flutter run -d chrome
```

### 3. Verify Sandbox Mode Enabled
Check `.env` file:
```bash
PAYMENT_SANDBOX_MODE=True
PAYMENT_TEST_MODE=True

# Kenya (M-Pesa)
MPESA_SANDBOX=True
MPESA_CONSUMER_KEY=your_test_key
MPESA_CONSUMER_SECRET=your_test_secret

# Zimbabwe (Paynow)
PAYNOW_SANDBOX=True
PAYNOW_INTEGRATION_ID=your_test_id
PAYNOW_INTEGRATION_KEY=your_test_key

# South Africa (Yoco/PayFast)
YOCO_SANDBOX=True
PAYFAST_SANDBOX=True
```

### 4. Seed Payment Providers
```bash
cd /home/tk/lms-prod/backend
python manage.py seed_country_providers
```

### 5. Verify Learnership Programmes Exist
```bash
python manage.py shell
>>> from apps.learnerships.models import LearnershipProgramme
>>> LearnershipProgramme.objects.count()
# Should return > 0
```

---

## 🧪 TEST SCENARIO 1: Kenya + M-Pesa (Most Common)

### Step 1: Navigate to Learnerships
```
URL: http://localhost:8000/learnerships
or
URL: https://www.hosiacademy.africa/learnerships
```

### Step 2: Select a Learnership Programme
Choose any open learnership, for example:
```
Title: "Occupational Health and Safety Learnership"
Duration: 12 months
Cost: KES 50,000 (or USD 500)
Location: Nairobi, Kenya
```

Click **"Enroll Now"** button.

### Step 3: Multi-Step Enrollment Modal Opens

#### Step 3.1: Choose Enrollment Type
```
Select: Individual Enrollment
(We'll test Corporate later)
```

#### Step 3.2: Personal Information
Fill in the form with **Kenyan test data**:
```
Full Name: John Kamau Mwangi
Email: john.kamau@test.com
Phone: +254708374166  ← IMPORTANT: Use this EXACT number for M-Pesa test
ID Number: 12345678
Date of Birth: 1990-05-15
Gender: Male

Address Details:
House No: 123
Street: Moi Avenue
Town/City: Nairobi
County: Nairobi
Country: Kenya
Postal Code: 00100

Occupation: Software Developer
Employment Status: Employed
Employer: Tech Solutions Ltd
Job Title: Junior Developer

Education:
Highest Qualification: Bachelor's Degree
Institution: University of Nairobi
Year: 2015

Emergency Contact:
Name: Jane Kamau
Phone: +254722123456
Relationship: Spouse
```

#### Step 3.3: Prerequisites Evidence Upload
The learnership will show required prerequisites. For each:

**Prerequisite 1: Bachelor's Degree**
```
Upload: Create a dummy PDF file
File name: degree_certificate.pdf
Content: Any PDF (test file, 1KB is fine)
```

**Prerequisite 2: ID Copy**
```
Upload: Create a dummy PDF
File name: id_copy.pdf
```

**Prerequisite 3: Proof of Residence**
```
Upload: Create a dummy PDF
File name: proof_of_residence.pdf
```

Click **"Continue to Payment"** when done.

#### Step 3.4: Payment Option Selection

**TWO payment plan options appear:**

**Option A: Full Payment (Upfront)**
```
Total Amount: KES 50,000
Pay Now: KES 50,000
```

**Option B: Deposit + Debit Order**
```
Total Amount: KES 50,000
Admin Fee (5%): KES 2,500
Deposit (30%): KES 15,000
Pay Now: KES 17,500 (Admin + Deposit)
Monthly: KES 2,917 × 12 months
```

**Select: Full Payment** (for this test)

#### Step 3.5: Payment Method Selection

Payment providers for Kenya appear:
```
📱 M-Pesa (Mobile Money) ← SELECT THIS
📱 Airtel Money
💳 Flutterwave (Cards)
💳 Paystack (Cards)
🏦 Pesapal (Bank Transfer)
```

**Click on "M-Pesa"**

### Step 4: M-Pesa Sandbox Payment Flow

#### 4.1: Redirect to M-Pesa Sandbox
```
URL: https://sandbox.safaricom.co.ke/
```

#### 4.2: Enter Test Phone Number
```
Phone: +254708374166  ← USE THIS EXACT NUMBER
Amount: KES 50,000 (or test amount KES 1,000)
```

Click **"Continue"** or **"Initiate STK Push"**

#### 4.3: M-Pesa PIN Simulator Appears
```
┌─────────────────────────────────┐
│  M-PESA                         │
│  Enter PIN to pay KES 1,000.00  │
│  to: Hosi Academy               │
│                                 │
│  [****]  ← Enter: 1234          │
│                                 │
│  [Cancel]     [OK]              │
└─────────────────────────────────┘
```

**Enter PIN: `1234`**

#### 4.4: Payment Success
```
✅ Payment Successful!
M-Pesa Transaction ID: MGH123456789
```

### Step 5: Backend Processes Payment

#### What Happens Behind the Scenes:

1. **M-Pesa sends webhook** to backend:
```http
POST /api/payments/webhooks/mpesa/
Content-Type: application/json

{
  "Body": {
    "stkCallback": {
      "MerchantRequestID": "12345",
      "CheckoutRequestID": "ws_CO_123456",
      "ResultCode": 0,
      "ResultDesc": "The service request processed successfully."
    }
  }
}
```

2. **Backend verifies webhook signature**

3. **Backend updates transaction**:
```python
PaymentTransaction.objects.create(
    amount=50000.00,
    currency='KES',
    provider='mpesa',
    status='successful',
    metadata={'is_sandbox': True}
)
```

4. **Backend creates provisional enrollment**:
```python
ProvisionalEnrollment.objects.create(
    user=user,
    programme=learnership,
    enrollment_type='learnership',
    status='provisional',
    payment_transaction=transaction
)
```

5. **User account created** (if guest):
```python
User.objects.create_user(
    email='john.kamau@test.com',
    username='john.kamau',
    password=random_password()
)
```

### Step 6: Payment Success Page Shown

```
┌─────────────────────────────────────────────────────────┐
│  ✅ PAYMENT SUCCESSFUL!                                  │
│                                                         │
│  Amount Paid: KES 50,000.00                             │
│  Transaction ID: TXN-MGH123456                          │
│  Reference: ENR-KE20260309-001                          │
│                                                         │
│  🎉 Enrollment Submitted!                                │
│                                                         │
│  Your learnership enrollment has been received.         │
│  Next steps:                                            │
│  1. Admin will verify your prerequisites (2-3 days)     │
│  2. You'll receive confirmation email                   │
│  3. Access granted to learning platform                 │
│                                                         │
│  [Go to Dashboard]  [View Enrollment Status]            │
└─────────────────────────────────────────────────────────┘
```

### Step 7: Email/SMS Notifications

**Email Received:**
```
Subject: Learnership Enrollment Confirmation - Hosi Academy

Dear John Kamau,

Thank you for enrolling in:
Occupational Health and Safety Learnership

Payment: KES 50,000.00 (Received ✅)
Reference: ENR-KE20260309-001

Next Steps:
1. Our admin team will review your uploaded documents
2. You'll receive confirmation within 2-3 business days
3. Once confirmed, you'll get access to the learning platform

Best regards,
Hosi Academy Team
```

**SMS Received:**
```
HOSI: Your learnership enrollment received. 
Ref: ENR-KE20260309-001. Admin review: 2-3 days. 
Check email for details.
```

### Step 8: Verify in Database

```bash
python manage.py shell
```

```python
from apps.learnerships.models import LearnershipEnrollment
from apps.payments.models import PaymentTransaction

# Check enrollment
enrollment = LearnershipEnrollment.objects.filter(
    user__email='john.kamau@test.com'
).first()

print(f"Status: {enrollment.status}")
# Expected: 'provisional' or 'pending_evidence'

print(f"Payment Status: {enrollment.payment_status}")
# Expected: 'paid'

# Check transaction
txn = PaymentTransaction.objects.filter(
    provider_reference='MGH123456789'
).first()

print(f"Transaction Status: {txn.status}")
# Expected: 'successful'
```

---

## 🧪 TEST SCENARIO 2: Zimbabwe + Cash at Office

### Step 1-3: Same as Kenya (Steps 1-3 above)

Use **Zimbabwean test data**:
```
Full Name: Tinashe Moyo
Email: tinashe.moyo@test.com
Phone: +263771234567
ID Number: ZW123456A
City: Harare
Country: Zimbabwe
```

### Step 4: Select Cash Payment

At payment method selection:
```
Select: 💵 Cash / In-Person Payment
```

### Step 5: Cash Payment Instructions Page Opens

```
┌─────────────────────────────────────────────────────────┐
│  💵 Cash Payment for Learnership                         │
│  Pay in person for: Occupational Health & Safety         │
│                                                         │
│  ┌───────────────────────────────────────────────────┐ │
│  │  Your Payment Reference:                           │ │
│  │  HOSI-LEARN-20260309-001  [📋 Copy]               │ │
│  └───────────────────────────────────────────────────┘ │
│                                                         │
│  ℹ️ How Cash Payment Works                              │
│  • Your spot is reserved for 14 days                   │
│  • Bring all required documents                        │
│  • Pay at our Harare office                            │
│                                                         │
│  📋 Payment Process (6 Steps)                           │
│  1️⃣ Receive Payment Reference                           │
│  2️⃣ Prepare Documents (ID, certificates, etc.)         │
│  3️⃣ Visit Our Office (Harare)                          │
│  4️⃣ Document Verification (15-30 min)                  │
│  5️⃣ Complete Payment & SETA Forms                      │
│  6️⃣ Enrollment Confirmed                                │
│                                                         │
│  📄 Required Documents [Expand ▼]                       │
│  • Payment reference code                               │
│  • Valid ID or Passport (original + copy)              │
│  • Highest qualification certificate                    │
│  • Proof of residence                                   │
│  • CV/Resume                                            │
│  • Motivational letter                                  │
│                                                         │
│  📍 Payment Locations [Expand ▼]                        │
│  Zimbabwe: Harare (Main Office)                         │
│                                                         │
│  ⏰ Timeline & Deadlines                                │
│  • Reservation: 7 days (prerequisites verification)     │
│  • Payment Deadline: Within 7 days                      │
│  • Verification: 15-30 minutes at office                │
│                                                         │
│  ⚠️ Important Notes                                     │
│  • All documents must be certified copies               │
│  • Provisional enrollment expires after 7 days          │
│  • SETA funding applications can be initiated           │
│                                                         │
│  [📞 Call Support]  [✉️ Email]  [🏃 I'll Visit Office]  │
└─────────────────────────────────────────────────────────┘
```

### Step 6: Click "I'll Visit Office"

Student confirms they understand the cash payment process.

### Step 7: Provisional Enrollment Created

Backend creates:
```python
ProvisionalEnrollment.objects.create(
    reference_code='PROV20260309XXXXX',
    status='cash_pending',
    payment_method='cash',
    expires_at=timezone.now() + timedelta(days=14),
    enrollment_type='learnership',
    programme=learnership,
    amount=500.00,
    currency='USD'
)
```

### Step 8: Success Dialog Shown

```
┌─────────────────────────────────────────────────────────┐
│  ✅ Payment Reference Generated                          │
│                                                         │
│  Reference: PROV20260309XXXXX  [📋 Copy]                │
│  Training: Occupational Health & Safety Learnership     │
│                                                         │
│  ⚠️ SEAT NOT SECURED UNTIL PAYMENT                       │
│  Your seat is NOT reserved. First-come-first-served.    │
│                                                         │
│  🕐 Payment Deadline: March 23, 2026                     │
│  (14 days from today)                                   │
│                                                         │
│  Payment Instructions:                                  │
│  • Visit Hosi Training Centre - Harare CBD              │
│  • Bring ID/Passport and payment reference              │
│  • Cash or mobile money accepted                        │
│  • Request receipt for payment confirmation             │
│                                                         │
│  ✓ Your enrollment confirmed ONLY after payment verified│
│                                                         │
│  [Cancel]  [I Understand]                               │
└─────────────────────────────────────────────────────────┘
```

### Step 9: Email/SMS Sent

**Email:**
```
Subject: Your Payment Reference - Hosi Academy

Dear Tinashe Moyo,

Your provisional enrollment reference:
PROV20260309XXXXX

Important:
• This reference expires on: March 23, 2026
• Visit our Harare office with this reference
• Bring all required documents (see attached list)
• Payment must be made within 14 days

Office Address:
Hosi Training Centre
123 Samora Machel Avenue
Harare, Zimbabwe

Best regards,
Hosi Academy Team
```

**SMS:**
```
HOSI: Your payment ref is PROV20260309XXXXX. 
Pay within 14 days at Harare office. 
Expires: Mar 23, 2026.
```

### Step 10: Verify in Database

```python
from apps.enrollments.models import ProvisionalEnrollment

enrollment = ProvisionalEnrollment.objects.get(
    reference_code='PROV20260309XXXXX'
)

print(f"Status: {enrollment.status}")
# Expected: 'cash_pending'

print(f"Expires: {enrollment.expires_at}")
# Expected: 14 days from now

print(f"Payment Method: {enrollment.payment_method}")
# Expected: 'cash'
```

---

## 🧪 TEST SCENARIO 3: South Africa + Yoco Card

### Step 1-3: Same as before

Use **South African test data**:
```
Full Name: Thabo Mbeki
Email: thabo.mbeki@test.com
Phone: +27123456789
ID Number: 9001015000080
City: Johannesburg
Country: South Africa
```

### Step 4: Select Card Payment

At payment method selection:
```
Select: 💳 Yoco (Card Payment)
```

### Step 5: Yoco Sandbox Payment Page

Redirected to:
```
https://sandbox.yoco.com/
```

### Step 6: Enter Test Card Details

```
Card Number: 4111 1111 1111 1111
CVV: 123
Expiry: 12/2030
Cardholder: Thabo Mbeki
```

Click **"Pay ZAR 10,000"**

### Step 7: Payment Success

```
✅ Payment Successful!
Transaction ID: YCO-123456
```

### Step 8: Same backend flow as Kenya M-Pesa test

---

## 🧪 TEST SCENARIO 4: Corporate Enrollment + Flutterwave

### Step 1: Select Corporate Enrollment

In multi-step modal:
```
Step 0: Choose Enrollment Type
Select: Corporate Enrollment
```

### Step 2: Enter Company Details

```
Company Name: ABC Corporation Ltd
Registration Number: REG-123456
Tax Number: VAT-789012
Contact Person: HR Manager
Email: hr@abccorp.com
Phone: +254201234567
Address: 456 Business Park, Nairobi
Country: Kenya
```

### Step 3: Add Learners

Add ONLY name and email for each learner:
```
Learner 1:
Name: John Kamau
Email: john.kamau@test.com

Learner 2:
Name: Jane Mwangi
Email: jane.mwangi@test.com

Learner 3:
Name: Peter Ochieng
Email: peter.ochieng@test.com
```

### Step 4: Payment Summary

```
Learnership: Occupational Health & Safety
Number of Learners: 3
Cost per Learner: KES 50,000
Total: KES 150,000

Deposit (30%): KES 45,000
Admin Fee (5%): KES 7,500
Pay Now: KES 52,500
```

### Step 5: Select Payment Method

```
Select: 💳 Flutterwave (Card Payment)
```

### Step 6: Flutterwave Sandbox

Redirected to:
```
https://sandbox.flutterwave.com/
```

Enter test card:
```
Card Number: 5531 8866 5214 2950
CVV: 577
Expiry: 09/2032
OTP: 12345
```

### Step 7: Corporate Invitations Sent

After payment success:
```python
# Backend sends email to each learner
for learner in corporate_learners:
    send_email(
        to=learner.email,
        subject="Complete Your Learnership Enrollment",
        body=f"""
Dear {learner.name},

Your company has enrolled you in:
Occupational Health & Safety Learnership

Click here to complete your enrollment:
https://www.hosiacademy.africa/enroll/corporate/{unique_token}

You will need to:
1. Complete your personal information
2. Upload prerequisite documents
3. Select individual payment option (if needed)

Best regards,
Hosi Academy Team
"""
    )
```

---

## 🧪 TEST SCENARIO 5: Installment Plan (Debit Order)

### Step 1-3: Same as individual enrollment

### Step 4: Select Installment Payment

```
Payment Option: Deposit + Debit Order

Total Amount: KES 50,000
Admin Fee (5%): KES 2,500
Deposit (30%): KES 15,000
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Pay Now: KES 17,500

Monthly Installments:
KES 2,917 × 12 months
```

### Step 5: Enter Bank Details

```
Bank Name: Equity Bank
Account Number: 0123456789
Branch Code: EQBL001
Account Type: Savings
Account Holder: John Kamau Mwangi
```

### Step 6: Select Payment Method

```
Select: M-Pesa (for deposit payment)
Phone: +254708374166
Amount: KES 17,500
```

### Step 7: Complete M-Pesa Payment

Same as Scenario 1, but amount is KES 17,500.

### Step 8: Debit Order Setup

Backend creates:
```python
LearnershipEnrollment.objects.create(
    user=user,
    programme=programme,
    payment_plan_type='deposit_debit',
    payment_status='partial_paid',
    amount_paid=17500.00,
    total_amount=50000.00,
    deposit_paid=15000.00,
    installments_remaining=12,
    debit_order_amount=2917.00,
    debit_order_active=False,  # Not yet active
    debit_order_reference='DEBIT-KE-001',
    status='debit_order_pending'
)
```

### Step 9: Admin Sets Up Debit Order

In Django Admin:
```
1. Navigate to: Admin → Learnerships → Enrollments
2. Find: John Kamau - Occupational Health & Safety
3. Click: "Activate Debit Order"
4. Enter debit order start date
5. Mark as active
```

Backend updates:
```python
enrollment.debit_order_active = True
enrollment.payment_status = 'debit_order_active'
enrollment.status = 'pending_evidence'  # Now waiting for prerequisites
enrollment.save()
```

---

## 🔍 Backend Verification Commands

### Check All Learnership Enrollments
```bash
python manage.py shell
```

```python
from apps.learnerships.models import LearnershipEnrollment
from apps.enrollments.models import ProvisionalEnrollment
from apps.payments.models import PaymentTransaction

# Get all learnership enrollments
enrollments = LearnershipEnrollment.objects.all()

for e in enrollments:
    print(f"""
─────────────────────────────────────
Student: {e.user.get_full_name()}
Email: {e.user.email}
Programme: {e.programme.title}
Status: {e.status}
Payment Status: {e.payment_status}
Payment Plan: {e.payment_plan_type}
Amount Paid: {e.amount_paid} {e.currency}
Total: {e.total_amount} {e.currency}
Enrollment Type: {e.enrollment_type}
Prerequisites Verified: {e.prerequisites_verified}
─────────────────────────────────────
""")
```

### Check Provisional Enrollments (Cash Payments)
```python
# Get cash pending enrollments
cash_pending = ProvisionalEnrollment.objects.filter(
    status='cash_pending',
    enrollment_type='learnership'
)

print(f"Cash Pending Enrollments: {cash_pending.count()}")

for e in cash_pending:
    print(f"""
Reference: {e.reference_code}
Student: {e.user.get_full_name()}
Programme: {e.programme.title}
Amount: {e.final_amount} {e.currency}
Expires: {e.expires_at}
Days Remaining: {(e.expires_at - timezone.now()).days}
""")
```

### Check Payment Transactions
```python
# Get successful M-Pesa transactions
mpesa_txns = PaymentTransaction.objects.filter(
    provider='mpesa',
    status='successful'
)

print(f"M-Pesa Transactions: {mpesa_txns.count()}")

for txn in mpesa_txns:
    print(f"""
Transaction ID: {txn.transaction_id}
Provider Ref: {txn.provider_reference}
Amount: {txn.amount} {txn.currency}
User: {txn.user.email}
Date: {txn.completed_at}
""")
```

---

## 🎯 Admin Workflow Testing

### Test Prerequisites Verification

1. **Login as Admin**
```
Email: admin@hosi.academy
Password: [your admin password]
```

2. **Navigate to Learnership Enrollments**
```
Admin Dashboard → Learnerships → Enrollments
```

3. **Find Pending Enrollment**
```
Filter by Status: pending_evidence or under_review
```

4. **Review Uploaded Evidence**
```
Click on enrollment → View Evidence
- Bachelor's Degree: [View PDF] ✓ Approve | ✗ Reject
- ID Copy: [View PDF] ✓ Approve | ✗ Reject
- Proof of Residence: [View PDF] ✓ Approve | ✗ Reject
```

5. **Approve All Evidence**
```
Click: "Approve All Prerequisites"
Add Notes: "All documents verified and approved"
```

6. **Confirm Enrollment**
```python
enrollment.prerequisites_verified = True
enrollment.status = 'confirmed'
enrollment.confirmed_at = timezone.now()
enrollment.save()
```

7. **Student Gets Access**
```
Email sent: "Your enrollment is confirmed!"
Student can now access learning platform
```

---

## 📊 Test Results Checklist

### Kenya M-Pesa Test
- [ ] Navigated to learnerships page
- [ ] Selected learnership programme
- [ ] Filled personal information (Kenyan data)
- [ ] Uploaded prerequisite evidence
- [ ] Selected full payment option
- [ ] Selected M-Pesa payment method
- [ ] Used test phone: +254708374166
- [ ] Entered PIN: 1234
- [ ] Payment successful
- [ ] Enrollment created in database
- [ ] Email confirmation received
- [ ] SMS confirmation received
- [ ] Status: provisional/pending_evidence

### Zimbabwe Cash Payment Test
- [ ] Selected cash payment method
- [ ] Read cash payment instructions
- [ ] Clicked "I'll Visit Office"
- [ ] Provisional enrollment created
- [ ] Reference code generated
- [ ] Expiry date set (14 days)
- [ ] Email with reference received
- [ ] Status: cash_pending

### South Africa Card Payment Test
- [ ] Selected Yoco/PayFast
- [ ] Used test card: 4111 1111 1111 1111
- [ ] Payment successful
- [ ] Enrollment confirmed

### Corporate Enrollment Test
- [ ] Selected corporate enrollment
- [ ] Entered company details
- [ ] Added 3 learners (name + email only)
- [ ] Paid deposit via Flutterwave
- [ ] Corporate invitations sent
- [ ] Each learner received email

### Installment Plan Test
- [ ] Selected deposit + debit order
- [ ] Entered bank account details
- [ ] Paid deposit via M-Pesa
- [ ] Status: debit_order_pending
- [ ] Admin can activate debit order

---

## 🐛 Common Issues & Solutions

### Issue 1: "No payment providers available"
**Solution:**
```bash
python manage.py seed_country_providers
python manage.py migrate
```

### Issue 2: M-Pesa test not working
**Solution:**
- Ensure you use EXACT test number: `+254708374166`
- Check MPESA_SANDBOX=True in .env
- Verify OAuth token generation in sandbox

### Issue 3: Cash payment not creating provisional enrollment
**Solution:**
```python
# Check if ProvisionalEnrollment model exists
from apps.enrollments.models import ProvisionalEnrollment
print(ProvisionalEnrollment.objects.count())
```

### Issue 4: Webhook not received
**Solution:**
```bash
# For local testing with ngrok
ngrok http 8000

# Update webhook URL in provider dashboard
https://YOUR_NGROK_ID.ngrok.io/api/payments/webhooks/mpesa/
```

### Issue 5: Prerequisites upload failing
**Solution:**
- Check file size limit (max 5MB per file)
- Ensure PDF/JPG/PNG formats only
- Verify media root directory permissions

---

## 📞 Support & Debugging

### View Logs
```bash
# Backend logs
tail -f /home/tk/lms-prod/backend/logs/debug.log

# Payment logs
tail -f /home/tk/lms-prod/backend/logs/payment.log

# SMS logs
tail -f /home/tk/lms-prod/backend/logs/sms.log
```

### Django Admin
```
URL: http://localhost:8000/admin/
Login: admin@hosi.academy

Navigate to:
- Learnerships → Enrollments
- Payments → Transactions
- Enrollments → Provisional Enrollments
```

### Database Queries
```python
# Count enrollments by status
from apps.learnerships.models import LearnershipEnrollment
from django.db.models import Count

LearnershipEnrollment.objects.values('status').annotate(count=Count('id'))
```

---

**Last Updated:** March 9, 2026  
**Status:** ✅ Ready for Testing  
**Sandbox Mode:** ENABLED for all providers
