# 📊 PAYMENT FLOW CURRENT STATE - COMPREHENSIVE DOCUMENTATION

**Last Updated:** March 18, 2026  
**Status:** ✅ Core Infrastructure Complete - Aligning Frontend to Backend

---

## 🎯 EXECUTIVE SUMMARY

The payment system is the tail-end of the enrollment flow across all pathways:
- **Masterclasses** (Corporate & Individual)
- **Learnerships** (Individual & Corporate Bulk)
- **Industry Training** (Role-based & Industry-specific)
- **Custom Selection** (AICERTS Courses)

### Current State
- ✅ **Backend**: Complete payment infrastructure with 58+ African providers
- ✅ **Adapters**: 30+ payment provider adapters (Flutterwave, M-Pesa, PayNow, etc.)
- ✅ **Webhooks**: Secure webhook handling with signature verification
- ✅ **Admin Tools**: Payment admin dashboard, EFT verification, failed provisioning
- ✅ **API Client**: Frontend has all necessary payment methods
- 🔄 **Frontend Flow**: Being aligned to backend (in progress)

---

## 📁 EXISTING DOCUMENTATION FILES

All payment documentation has been consolidated. Reference these files:

### Primary Documentation
1. **`/backend/apps/payments/PAYMENT_SANDBOX_TESTING_GUIDE.md`** - Sandbox credentials & test scenarios
2. **`/backend/PAYMENT_SANDBOX_GUIDE.md`** - General sandbox testing guide
3. **`/.agent/docs/payment_flow.md`** - Payment & enrollment flow architecture
4. **`/PAYMENT_FLOW_IMPLEMENTATION_SUMMARY.md`** - Production readiness summary
5. **`/PAYMENT_MONITORING_ALERTS_CONFIG.md`** - Monitoring & alerting configuration

### Specialized Documentation
- **Card Payments**: `CARD_PAYMENT_ALWAYS_AVAILABLE_FIX.md`, `GENERIC_CARD_PAYMENT_INTERFACE_IMPLEMENTATION.md`
- **Mobile Money**: `MOBILE_MONEY_PAYMENT_INTERFACE_IMPLEMENTATION.md`, `MPESA_PAYMENT_FLOW.md`
- **Cash/On-Site**: `CASH_PAYMENT_INSTRUCTIONS_IMPLEMENTATION.md`, `ON_SITE_PAYMENT_IMPLEMENTATION.md`
- **EFT/Bank**: `CARD_PAYMENT_VS_EFT_EXPLAINED.md`, `PAYMENT_METHODS_CARD_VS_EFT_SPECIFICATION.md`
- **QR Codes**: `QR_CODE_PAYMENT_INTERFACE_IMPLEMENTATION.md`
- **Admin**: `PAYMENT_ADMIN_DASHBOARD_OPTIMIZATION.md`

---

## 🏗️ BACKEND ARCHITECTURE

### Directory Structure
```
backend/apps/payments/
├── adapters/                    # Payment provider adapters (30+)
│   ├── base.py                 # Base adapter interface
│   ├── flutterwave.py          # Pan-African aggregator
│   ├── mpesa.py                # M-Pesa Kenya
│   ├── paynow.py               # Zimbabwe exclusive
│   ├── paystack.py             # Nigeria/Ghana
│   ├── stripe_adapter.py       # International cards
│   ├── fawry.py                # Egypt
│   ├── paypal.py               # Diaspora
│   └── ... (23 more)
├── models/                      # Database models
│   ├── payment_models.py       # PaymentTransaction, Order, etc.
│   ├── provider_models.py      # ProviderCountryConfig, etc.
│   └── exchange_rate_models.py # Currency exchange rates
├── services/
│   ├── payment_service.py      # Main payment orchestration
│   ├── geolocation_service.py  # IP-based country detection
│   └── sentry_service.py       # Error tracking & analytics
├── views/
│   ├── payment_views.py        # Initiate payment, providers
│   ├── webhook_views.py        # Webhook handlers
│   ├── eft_views.py            # EFT/bank transfer
│   ├── cash_payment_views.py   # On-site/cash payments
│   └── admin_views.py          # Admin dashboards
└── urls.py                      # API routing
```

### Key Backend Models

#### PaymentTransaction
```python
class PaymentTransaction(models.Model):
    transaction_id = models.CharField(max_length=100, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, null=True, on_delete=models.SET_NULL)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3)
    country = models.CharField(max_length=2)
    provider = models.CharField(max_length=50)
    status = models.CharField(max_length=20)  # pending, successful, failed
    payment_method = models.CharField(max_length=50)
    is_corporate = models.BooleanField(default=False)
    company_name = models.CharField(max_length=255, blank=True)
    individual_name = models.CharField(max_length=255, blank=True)
    enrollment_type = models.CharField(max_length=50)  # masterclass, learnership, etc.
    metadata = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### ProviderCountryConfig
```python
class ProviderCountryConfig(models.Model):
    provider = models.ForeignKey(PaymentProviderModel, on_delete=models.CASCADE)
    country = models.CharField(max_length=2)
    is_active = models.BooleanField(default=True)
    min_amount = models.DecimalField(max_digits=10, decimal_places=2)
    max_amount = models.DecimalField(max_digits=10, decimal_places=2)
    fee_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    fixed_fee = models.DecimalField(max_digits=10, decimal_places=2)
    supported_currencies = ArrayField(models.CharField(max_length=3))
    supported_methods = ArrayField(models.CharField(max_length=50))
```

### Backend API Endpoints

#### Payment Initiation & Providers
```
GET  /api/v1/payments/providers/              # Get available providers by country
GET  /api/v1/payments/providers-by-category/  # Get providers by category (card, mobile_money, eft)
POST /api/v1/payments/initiate/               # Initiate payment (2-stage flow)
GET  /api/v1/payments/verify/<reference>/     # Verify payment status
POST /api/v1/payments/callback/<id>/          # Payment callback handler
```

#### EFT / Bank Transfer
```
POST /api/v1/payments/eft/initiate/           # Initiate EFT payment
POST /api/v1/payments/eft/submit-bank-details/ # Submit bank account details
GET  /api/v1/payments/eft/status/<ref>/       # Check EFT status
POST /api/v1/payments/eft/upload-pop/<ref>/   # Upload proof of payment
GET  /api/v1/payments/eft/admin/pending/      # Get pending EFT payments (admin)
POST /api/v1/payments/eft/admin/verify/<ref>/ # Verify EFT payment (admin)
```

#### Cash / On-Site Payment
```
POST /api/v1/payments/on-site/create/         # Create on-site enrollment
GET  /api/v1/payments/on-site/<ref>/          # Get on-site enrollment
POST /api/v1/payments/on-site/<ref>/settle/   # Settle on-site payment
GET  /api/v1/payments/on-site/admin/pending/  # Get pending on-site payments (admin)
```

#### Webhooks
```
POST /api/v1/payments/webhooks/<provider>/    # Provider webhook handler
POST /api/v1/payments/webhooks/<provider>/<country>/ # Country-specific webhook
```

#### Admin Dashboards
```
GET  /api/v1/payments/admin/operations/data/         # Operations dashboard data
GET  /api/v1/payments/admin/marketing/analytics/     # Marketing analytics
GET  /api/v1/payments/admin/sales/analytics/         # Sales analytics
GET  /api/v1/payments/admin/failed-provisioning/     # Failed provisioning data
POST /api/v1/payments/admin/failed-provisioning/<id>/retry/ # Retry provisioning
POST /api/v1/payments/admin/failed-provisioning/<id>/mark-resolved/ # Mark resolved
```

---

## 🖥️ FRONTEND ARCHITECTURE

### Directory Structure
```
frontend/lib/src/
├── core/
│   ├── api/
│   │   └── api_client.dart              # API methods for payments
│   ├── services/
│   │   ├── payment_service_wrapper.dart # Payment orchestration
│   │   └── payment_status_poller.dart   # Payment status polling
│   └── config/
│       ├── payment_config.dart          # Payment provider config
│       └── african_payment_gateways.dart # Gateway configurations
├── presentation/
│   ├── pages/
│   │   ├── payment/
│   │   │   ├── payment_provider_selection_page.dart # Provider selection UI
│   │   │   ├── payment_result_page.dart              # Success/failure page
│   │   │   ├── cash_payment_instructions_page.dart   # Cash payment UI
│   │   │   └── eft_payment_widget.dart               # EFT payment widget
│   │   └── onboarding/
│   │       └── widgets/
│   │           └── overlays/
│   │               ├── corporate_overlay.dart        # Corporate enrollment
│   │               └── custom_selection_overlay.dart # Custom selection
│   └── widgets/
│       ├── modals/
│       │   ├── multi_step_enrollment_modal.dart      # Masterclass enrollment
│       │   ├── multi_step_learnership_enrollment_modal.dart # Learnerships
│       │   └── aicerts/
│       │       ├── multi_step_aicerts_custom_selection_modal.dart
│       │       └── multi_step_aicerts_industry_training_modal.dart
│       └── payment/
│           ├── hosted_checkout_widget.dart           # WebView checkout
│           ├── eft_payment_widget.dart               # EFT instructions
│           └── qr_payment_widget.dart                # QR code display
└── data/
    └── models/
        ├── payment_enums.dart            # Payment enums
        ├── payment_transaction_models.dart # Transaction models
        └── order_models.dart             # Order models
```

### Frontend Payment Service

#### PaymentServiceWrapper (NEW)
```dart
class PaymentServiceWrapper {
  // Main payment initiation
  Future<Map<String, dynamic>> initiatePayment({
    required String programId,
    required String programType,
    required double amount,
    required String currency,
    required String country,
    Map<String, dynamic>? metadata,
    String? provider,
  });

  // Get available providers
  Future<List<Map<String, dynamic>>> getAvailableProviders({
    required String country,
    double? amount,
    String? currency,
  });

  // Start polling payment status
  PaymentStatusPoller startPaymentPolling({
    required String reference,
    required Function(String status, Map<String, dynamic>? data) onStatusChange,
    Function(String error)? onError,
    Function()? onComplete,
  });

  // Upload proof of payment
  Future<Map<String, dynamic>> uploadProofOfPayment({
    required String reference,
    required Uint8List fileBytes,
    required String fileName,
  });

  // Create cash payment reservation
  Future<Map<String, dynamic>> createCashPaymentReservation({
    required String programId,
    required String programType,
    required Map<String, dynamic> userData,
    required double amount,
  });

  // Finalize enrollment after payment
  Future<Map<String, dynamic>> finalizeEnrollment({
    required String reference,
    required String programType,
    required int programId,
    required Map<String, dynamic> metadata,
  });
}
```

#### PaymentStatusPoller (NEW)
```dart
class PaymentStatusPoller {
  final String reference;
  final Function(String status, Map<String, dynamic>? data) onStatusChange;
  final Function(String error)? onError;
  final Function()? onComplete;
  final Duration pollingInterval;
  final Duration timeout;

  void start();   // Start polling
  void stop();    // Stop polling
  bool get isPolling;
  String get lastKnownStatus;
}
```

---

## 🔄 COMPLETE PAYMENT FLOW

### Stage 1: Enrollment Form → Reference Generation

```
User fills enrollment form
       ↓
Frontend validates data
       ↓
ApiClient.initiatePayment()
  - programId
  - type (masterclass, learnership, etc.)
  - amount
  - metadata (individual_details, corporate_details)
  - NO provider = Stage 1
       ↓
Backend creates PaymentTransaction
  - status: 'pending'
  - generates reference: 'ENR-ABC123'
       ↓
Returns reference to frontend
```

### Stage 2: Provider Selection → Payment Initiation

```
Frontend shows PaymentProviderSelectionPage
       ↓
User selects payment category:
  - Card Payment
  - Mobile Money
  - EFT / Bank Transfer
  - QR Code
  - Cash / In-Person
       ↓
User selects specific provider
       ↓
ApiClient.initiatePayment() AGAIN
  - Same data + provider_code
  - Stage 2 = with provider
       ↓
Backend calls provider adapter
  - FlutterwaveAdapter.initiatePayment()
  - MpesaAdapter.initiatePayment()
  - etc.
       ↓
Provider returns:
  - checkout_url (redirect)
  - OR STK push trigger (mobile money)
  - OR reference number (EFT)
  - OR QR code
```

### Stage 3: Payment Processing

#### Flow A: Redirect Payment (Card/EFT via Flutterwave)
```
Frontend opens HostedCheckoutWidget (WebView)
       ↓
User enters card details on provider page
       ↓
Provider processes payment
       ↓
Provider webhook → Backend
  - /api/v1/payments/webhooks/flutterwave/
  - Updates PaymentTransaction.status = 'successful'
       ↓
Provider redirects to callback URL
       ↓
Frontend shows PaymentSuccessPage
       ↓
ApiClient.finalizeEnrollment()
  - reference
  - programType
  - programId
  - full enrollmentPayload
       ↓
Backend verifies payment status
       ↓
If successful:
  - Creates enrollment record
  - Provisions access (AICERTS API)
  - Sends confirmation email
  - Returns enrollment_id
       ↓
User gets access to courses
```

#### Flow B: Mobile Money (M-Pesa STK Push)
```
Frontend shows phone input
       ↓
ApiClient.initiatePayment(provider='mpesa')
       ↓
Backend calls MpesaAdapter
  - Daraja API: /mpesa/stkpush/v1/processrequest
       ↓
User receives STK push on phone
       ↓
User enters PIN: 1234
       ↓
M-Pesa callback → Backend webhook
  - /api/v1/payments/webhooks/mpesa/
  - Updates PaymentTransaction.status
       ↓
Frontend polls status every 5s
  - PaymentStatusPoller.start()
       ↓
Status changes to 'successful'
       ↓
ApiClient.finalizeEnrollment()
       ↓
User gets access
```

#### Flow C: EFT / Bank Transfer
```
Frontend shows EFT instructions:
  - Bank name
  - Account number
  - Account holder
  - Branch code
  - Reference: EFT-ABC123
       ↓
User makes bank transfer from their banking app
       ↓
Frontend shows "Upload Proof of Payment"
       ↓
ApiClient.uploadProofOfPayment()
  - reference
  - fileBytes (PDF/image)
  - fileName
       ↓
Backend stores file
  - Updates PaymentTransaction.status = 'pending_verification'
  - Creates ProvisionalEnrollment
       ↓
Admin dashboard shows pending EFT
       ↓
Admin verifies payment manually
  - Checks bank statement
  - Clicks "Verify Payment"
       ↓
Backend updates status = 'successful'
       ↓
ApiClient.finalizeEnrollment()
       ↓
User gets access
```

#### Flow D: Cash / On-Site Payment
```
Frontend shows cash payment instructions:
  - Office location
  - Google Maps link
  - Office hours
  - Reference: CASH-ABC123
       ↓
ApiClient.createOnSiteEnrollment()
       ↓
Backend creates ProvisionalEnrollment
  - status: 'cash_pending'
  - expires_at: +7 days
       ↓
User visits office
       ↓
Cashier verifies payment
  - /api/v1/payments/on-site/<ref>/settle/
       ↓
Backend updates status = 'successful'
       ↓
ApiClient.finalizeEnrollment()
       ↓
User gets access
```

---

## 🎓 ENROLLMENT PATHWAY SPECIFICS

### 1. Masterclasses

**Individual Enrollment:**
```dart
// File: multi_step_enrollment_modal.dart
final enrollmentData = {
  'enrollment_type': 'masterclass',
  'program_id': masterclassId,
  'is_corporate': false,
  'individual_details': {
    'email': email,
    'full_name': fullName,
    'phone': phone,
  },
};

await paymentService.initiatePayment(
  programId: masterclassId.toString(),
  programType: 'masterclass',
  amount: price,
  currency: 'USD',
  country: country,
  metadata: enrollmentData,
);
```

**Corporate Enrollment:**
```dart
final enrollmentData = {
  'enrollment_type': 'masterclass',
  'program_id': masterclassId,
  'is_corporate': true,
  'corporate_details': {
    'company_name': companyName,
    'contact_email': companyEmail,
    'contact_phone': companyPhone,
    'registration_number': regNumber,
    'tax_number': taxNumber,
    'billing_contact_name': billingName,
    'billing_contact_email': billingEmail,
  },
  'learners': [
    {'name': 'Learner 1', 'email': 'l1@example.com'},
    {'name': 'Learner 2', 'email': 'l2@example.com'},
  ],
};
```

### 2. Learnerships

**Key Difference:** Provisional enrollment with 7-day verification window

```dart
// File: multi_step_learnership_enrollment_modal.dart
final enrollmentData = {
  'enrollment_type': 'learnership',
  'program_id': learnershipId,
  'payment_option': paymentOption, // 'upfront', 'installments', 'cash'
  'individual_details': {
    'email': email,
    'full_name': fullName,
    'id_number': idNumber,
    'prerequisites': prerequisiteFiles,
  },
};

// After payment success
await paymentService.finalizeEnrollment(
  reference: reference,
  programType: 'learnership',
  programId: learnershipId,
  metadata: enrollmentData,
);

// Backend creates:
// - ProvisionalEnrollment (status: 'provisional')
// - expires_at: DateTime.now() + 7 days
// - Admin must verify prerequisites
```

**Corporate Bulk Enrollment:**
```dart
final corporateData = {
  'enrollment_type': 'learnership',
  'is_corporate': true,
  'payment_option': 'installments', // Corporate always uses installments
  'corporate_details': {
    'company_name': companyName,
    'contact_email': companyEmail,
    'number_of_learners': learnerCount,
  },
  'learners': [
    {'name': 'Learner 1', 'email': 'l1@company.com'},
    {'name': 'Learner 2', 'email': 'l2@company.com'},
    // ... more learners
  ],
};

// Backend:
// - Creates ProvisionalEnrollment for each learner
// - Company pays deposit (e.g., 50%)
// - Each learner receives email to complete personal details
```

### 3. Industry Training

```dart
// File: multi_step_aicerts_industry_training_modal.dart
final enrollmentData = {
  'enrollment_type': 'industry_training',
  'program_id': courseId,
  'industry': industryType,
  'role': roleType,
  'experience_level': experienceLevel,
  'stream_type': streamType, // 'technical' or 'professional'
  'individual_details': {
    'email': email,
    'full_name': fullName,
  },
};
```

### 4. Custom Selection (AICERTS)

```dart
// File: multi_step_aicerts_custom_selection_modal.dart
final enrollmentData = {
  'enrollment_type': 'custom_selection',
  'courses': selectedCourseIds,
  'is_corporate': isCorporate,
  'quantity': quantity,
  'stream_type': streamType,
  'individual_details': {
    'email': email,
    'full_name': fullName,
  },
};

// Backend calculates dynamic pricing based on:
// - Number of courses
// - Corporate vs individual
// - Bundle discounts
```

---

## 💳 PAYMENT PROVIDERS BY CATEGORY

### Card Payments
- **Flutterwave** - Pan-African (30+ countries)
- **Paystack** - Nigeria, Ghana, Kenya, South Africa
- **Stripe** - International (US, EU, UK)
- **PayPal** - Diaspora payments
- **Yoco** - South Africa
- **PayFast** - South Africa

### Mobile Money
- **M-Pesa** - Kenya, Tanzania, Mozambique, DRC, Lesotho
- **MTN MoMo** - Ghana, Uganda, Rwanda, Benin, Cameroon
- **Airtel Money** - Kenya, Uganda, Tanzania, Zambia, Malawi
- **Orange Money** - Côte d'Ivoire, Cameroon, Burkina Faso, Mali
- **Wave** - Senegal, Côte d'Ivoire
- **EcoCash** - Zimbabwe
- **OneMoney** - Zimbabwe
- **Telecash** - Zimbabwe

### EFT / Bank Transfer
- **Flutterwave EFT** - Instant EFT (South Africa, Kenya, Nigeria)
- **Ozow** - South Africa instant EFT
- **PayNow EFT** - Zimbabwe bank transfer
- **Virtual Accounts** - Generated per transaction

### Cash / In-Person
- **On-Site Payment** - Hosi Training Centre, Pretoria
- **Fawry** - Egypt cash network (15,000+ locations)

### QR Code Payments
- **Flutterwave QR** - Pan-African
- **PayNow QR** - Zimbabwe
- **Fawry QR** - Egypt

---

## 🧪 TESTING GUIDE

### Sandbox Credentials

See `/backend/apps/payments/PAYMENT_SANDBOX_TESTING_GUIDE.md` for complete credentials.

**Quick Start:**
```bash
# List all sandbox tests
cd /home/tk/lms-prod/backend
python manage.py test_payment_sandbox --list

# Test specific provider
python manage.py test_payment_sandbox --provider=flutterwave
python manage.py test_payment_sandbox --provider=mpesa
python manage.py test_payment_sandbox --provider=paynow
```

### Test Payment Flow

**1. Card Payment (Flutterwave Sandbox)**
```dart
// Use test card:
cardNumber: '4543474001573969'
cvv: '577'
expiry: '09/2026'

// Expected flow:
// 1. Opens Flutterwave checkout
// 2. Enters card details
// 3. 3DS authentication (sandbox: approve)
// 4. Redirects back to app
// 5. Shows success page
```

**2. M-Pesa STK Push (Safaricom Sandbox)**
```dart
// Use test phone:
phone: '+254708374166'

// Expected flow:
// 1. Enters phone number
// 2. Receives STK push on simulator
// 3. Enters PIN: 1234
// 4. Frontend polls status
// 5. Status changes to 'successful'
// 6. Shows success page
```

**3. EFT / Bank Transfer**
```dart
// Expected flow:
// 1. Shows bank details
// 2. User "makes transfer" (sandbox)
// 3. Uploads fake POP (PDF/image)
// 4. Admin verifies in dashboard
// 5. Status changes to 'successful'
```

**4. Cash Payment**
```dart
// Expected flow:
// 1. Shows office location & map
// 2. Generates reference: CASH-ABC123
// 3. Creates provisional enrollment
// 4. Admin settles in dashboard
// 5. Status changes to 'successful'
```

---

## 📊 MONITORING & ALERTS

### Prometheus Metrics
```promql
# Payment success rate
rate(payment_transactions_total{status="successful"}[5m]) 
/ 
rate(payment_transactions_total[5m])

# Failed provisioning queue
provisioning_tasks_failed_total

# Webhook latency
histogram_quantile(0.95, rate(webhook_processing_duration_seconds_bucket[5m]))
```

### Grafana Dashboards
1. **Payment Success Rate** - 24h time series by provider
2. **Transactions by Provider** - Pie chart
3. **Failed Provisioning Queue** - Stat with thresholds
4. **Webhook Processing Latency** - Heatmap
5. **Revenue by Country** - Bar chart

### Alerts
| Alert | Threshold | Severity | Channel |
|-------|-----------|----------|---------|
| Low Payment Success Rate | <90% for 5min | Warning | Slack + Email |
| Payment Initiation Failure Spike | >10 in 5min | Critical | PagerDuty |
| Webhook Signature Failure | >0 | Critical | PagerDuty |
| High Provisioning Failure Rate | >5% for 10min | Warning | Slack |

---

## 🚀 DEPLOYMENT CHECKLIST

### Backend
- [ ] All payment adapters configured in `.env`
- [ ] Webhook URLs registered with providers
- [ ] SSL certificates valid
- [ ] Database migrations applied
- [ ] Sentry DSN configured
- [ ] Prometheus metrics endpoint accessible

### Frontend
- [ ] Payment provider keys configured
- [ ] WebView allowed for hosted checkout
- [ ] File upload permissions for POP
- [ ] Push notifications configured (optional)

### Testing
- [ ] All sandbox providers tested
- [ ] Webhook signatures verified
- [ ] Failed payment scenarios tested
- [ ] Admin dashboards functional
- [ ] Mobile money STK push tested
- [ ] EFT verification flow tested

---

## 📝 NEXT STEPS

### Priority 1 (Critical)
1. ✅ Align frontend payment flow to backend (IN PROGRESS)
2. ✅ Add payment status polling (COMPLETED)
3. ✅ Add EFT proof of payment upload (COMPLETED)
4. ✅ Add cash payment reservation (COMPLETED)
5. ⏳ Test all payment providers end-to-end

### Priority 2 (High)
6. ⏳ Integrate M-Pesa STK Push with phone validation
7. ⏳ Add PayPal for diaspora payments
8. ⏳ Implement hosted checkout for Flutterwave/Stripe
9. ⏳ Add webhook signature verification logging

### Priority 3 (Medium)
10. ⏳ Add payment history view for users
11. ⏳ Implement installment payment tracking
12. ⏳ Add refund initiation from admin dashboard

---

## 📞 SUPPORT

### Payment Provider Support Contacts
- **Flutterwave**: support@flutterwave.com
- **Paystack**: support@paystack.com
- **M-Pesa**: developers@safaricom.co.ke
- **PayNow**: support@paynow.co.zw
- **Stripe**: support@stripe.com

### Internal Escalation
1. Check payment transaction logs: `/api/v1/payments/admin/operations/data/`
2. Check webhook logs: `/api/v1/payments/webhooks/<provider>/`
3. Check failed provisioning: `/api/v1/payments/admin/failed-provisioning/`
4. Contact payment admin team

---

**END OF DOCUMENTATION**
