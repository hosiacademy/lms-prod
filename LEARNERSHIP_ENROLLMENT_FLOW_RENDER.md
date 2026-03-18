# Learnership Enrollment Page Flow - Render for Payment Flow Work

## Overview

This document renders the complete Learnership Enrollment page flow to enable work on the payment flow integration.

---

## 📊 Current Architecture

### Frontend Components

```
┌─────────────────────────────────────────────────────────────────┐
│                    LearnershipEnrollmentPage                    │
│                    /learnerships route                          │
│  - Browse available learnerships (AI & Blockchain category)     │
│  - Filter by specialization, country, city                      │
│  - Search functionality with AI assistant integration           │
│  - Pathways diagram toggle                                      │
│  - Enrollment marquee for upcoming programs                     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ User taps "Enroll" on card
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│          MultiStepLearnershipEnrollmentModal                    │
│          (Modal Dialog - 5 steps individual / 4 steps corporate)│
│                                                                 │
│  STEP 0: Enrollment Type Selection                              │
│          ├─ Individual Enrollment                               │
│          └─ Corporate Enrollment                                │
│                                                                 │
│  INDIVIDUAL PATH (5 steps):                                     │
│  STEP 1: Personal Information Form                              │
│          - Full name, email, phone, DOB, ID number              │
│          - Address, postal code, gender                         │
│          - Education level, occupation, institution             │
│          - Emergency contact details                            │
│          - Banking details (for refunds/stipends)               │
│          - Location cascading dropdowns (Country→State→City)    │
│          - Pre-fill from user profile (if allowPrefill=true)    │
│                                                                 │
│  STEP 2: Prerequisites Evidence Upload                          │
│          - Upload files for each prerequisite                   │
│          - File picker with type validation                     │
│          - Multiple documents per prerequisite allowed          │
│                                                                 │
│  STEP 3: Payment Option Selection                               │
│          ├─ Upfront (full payment)                              │
│          ├─ Installments (30% deposit + 5% admin fee + monthly) │
│          └─ Cash (pay at office later)                          │
│          - Payment plan calculation display                     │
│          - Corporate MUST use installments (business rule)      │
│                                                                 │
│  STEP 4: Review and Submit                                      │
│          - Display all collected data                           │
│          - Terms acceptance checkbox                            │
│          - Submit button → API call                             │
│                                                                 │
│  CORPORATE PATH (4 steps):                                      │
│  STEP 1: Company Information Form                               │
│          - Company name, registration number                    │
│          - Company contact email, phone                         │
│          - Billing address                                      │
│          - Number of learners                                   │
│          - Location cascading dropdowns                         │
│                                                                 │
│  STEP 2: Add Learners (Name + Email only)                       │
│          - Dynamic list of learners                             │
│          - Each learner gets email invitation link              │
│          - Learners complete their own enrollment separately    │
│                                                                 │
│  STEP 3: Corporate Payment Selection                            │
│          - Installment plan only (business rule)                │
│          - Deposit calculation for all learners                 │
│          - Admin fee calculation                                │
│                                                                 │
│  STEP 4: Review and Submit                                      │
│          - Company + learners summary                           │
│          - Terms acceptance                                     │
│          - Submit → API call                                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Form submission
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              Payment Initiation (ApiClient)                     │
│                                                                 │
│  Endpoint: POST /api/v1/payments/initiate/                      │
│                                                                 │
│  Payload:                                                       │
│  {                                                              │
│    "program_id": "<learnership_id>",                            │
│    "type": "learnership",                                       │
│    "amount": <calculated_total>,                                │
│    "metadata": {                                                │
│      "enrollment_type": "individual|company",                   │
│      "programme_id": "<id>",                                    │
│      "programme_title": "<title>",                              │
│      "programme_role": "<role>",                                │
│      "currency": "ZAR|USD",                                     │
│      ...learner_data OR company_data                            │
│    }                                                            │
│  }                                                              │
│                                                                 │
│  Response:                                                      │
│  {                                                              │
│    "success": true,                                             │
│    "reference": "<payment_reference>",                          │
│    "amount": <amount>,                                          │
│    ...                                                          │
│  }                                                              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Navigate with payment reference
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│          PaymentProviderSelectionPage                           │
│          (Dialog Modal)                                         │
│                                                                 │
│  - Fetch available payment providers for country                │
│  - Provider selection (cards, mobile money, EFT, QR, cash)      │
│  - Bank selection for EFT transfers                             │
│  - Hosted checkout widget integration                           │
│  - Payment status polling                                       │
│  - Success/failure handling                                     │
│                                                                 │
│  Parameters:                                                    │
│  - reference: Payment reference from initiatePayment            │
│  - amount: Total amount to pay                                  │
│  - currency: ZAR/USD                                            │
│  - country: ZA/etc                                              │
│  - programId: Learnership programme ID                          │
│  - programType: "learnership"                                   │
│  - paymentMetadata: Minimal data for payment intent             │
│  - enrollmentPayload: Full enrollment data for finalization     │
│                                                                 │
│  On Success:                                                    │
│  - Navigate to PaymentResultPage                                │
│  - Trigger enrollment finalization API                          │
│  - Show success confirmation                                    │
│                                                                 │
│  On Failure:                                                    │
│  - Show error message                                           │
│  - Allow retry                                                  │
│  - Keep enrollment in provisional state                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Payment success
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              Enrollment Finalization                            │
│                                                                 │
│  Endpoint: POST /api/v1/payments/finalize-enrollment/           │
│                                                                 │
│  Payload:                                                       │
│  {                                                              │
│    "reference": "<payment_reference>",                          │
│    "enrollment_payload": { ...full_enrollment_data... }         │
│  }                                                              │
│                                                                 │
│  Creates:                                                       │
│  - LearnershipEnrollment record                                 │
│  - Links to payment Order                                       │
│  - Sets enrollment status (Provisional/Confirmed)               │
│  - Triggers notification emails                                 │
│  - For corporate: sends email invitations to learners           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔗 Routing Configuration

```dart
// app_router.dart

// Main learnership enrollment page
GoRoute(
  path: '/learnerships',
  name: 'learnerships',
  pageBuilder: (context, state) => MaterialPage(
    key: state.pageKey,
    child: const LearnershipEnrollmentPage(),
  ),
),

// Role-specific learnership route (placeholder)
GoRoute(
  path: '/learnerships/:role',
  name: 'learnerships-role',
  pageBuilder: (context, state) {
    final role = state.pathParameters['role'];
    return MaterialPage(
      key: state.pageKey,
      child: Scaffold(
        appBar: AppBar(title: Text('Learnerships - ${role ?? "All"}')),
        body: Center(
          child: Text('Learnership Programme for $role - Coming Soon'),
        ),
      ),
    );
  },
),
```

---

## 🏗 Backend API Endpoints

### 1. Payment Calculation
```
POST /api/v1/payments/calculate-learnership-plan/

Request:
{
  "programme_id": 1,
  "payment_option": "upfront|installments|cash",
  "is_corporate": false,
  "learner_count": 1,
  "currency": "USD"
}

Response:
{
  "success": true,
  "programme_id": 1,
  "programme_title": "SOC Analyst Learnership",
  "payment_option": "upfront",
  "base_price": 12000.00,
  "calculated_prices": {
    "total_amount": 12000.00,
    "deposit_amount": 3600.00,      // 30% for installments
    "admin_fee": 180.00,            // 5% of deposit
    "monthly_installment": 700.00,  // (Total - deposit) / duration
    "deposit_due_now": 3780.00      // Deposit + admin fee
  },
  "breakdown": {
    "deposit_percentage": 30,
    "admin_fee_percentage": 5,
    "duration_months": 12,
    "installment_count": 12,
    "currency": "USD"
  },
  "validation": {
    "is_valid": true,
    "allowed_options": ["upfront", "installments", "cash"],
    "business_rules": {
      "corporate_must_use_installments": true,
      "requires_prerequisite_evidence": true,
      "payment_options": ["upfront", "installments", "cash"]
    }
  }
}
```

### 2. Payment Validation
```
POST /api/v1/payments/validate-learnership-payment/

Request:
{
  "programme_id": 1,
  "payment_option": "installments",
  "payment_amount": 3780.00,
  "is_corporate": false
}

Response:
{
  "success": true,
  "validation": {
    "payment_option_valid": true,
    "amount_valid": true,
    "programme_available": true,
    "business_rules_valid": true,
    "slots_available": true
  },
  "programme_info": {
    "title": "SOC Analyst Learnership",
    "duration_months": 12,
    "has_prerequisites": true,
    "requires_evidence": true
  }
}
```

### 3. Payment Initiation
```
POST /api/v1/payments/initiate/

Request:
{
  "program_id": "1",
  "type": "learnership",
  "amount": 3780.00,
  "metadata": {
    "enrollment_type": "individual",
    "programme_id": "1",
    "programme_title": "SOC Analyst Learnership",
    "programme_role": "SOC Analyst",
    "currency": "ZAR",
    ...learner_data
  }
}

Response:
{
  "success": true,
  "reference": "PAY-LEARN-123456",
  "amount": 3780.00,
  "currency": "ZAR"
}
```

### 4. Enrollment Finalization
```
POST /api/v1/payments/finalize-enrollment/

Request:
{
  "reference": "PAY-LEARN-123456",
  "enrollment_payload": {
    "enrollment_type": "individual",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    ...all_learner_data
  }
}

Response:
{
  "success": true,
  "enrollment_id": 789,
  "status": "provisional",
  "message": "Enrollment created successfully"
}
```

---

## 💰 Payment Business Rules

### Individual Learners
| Payment Option | Deposit | Admin Fee | Installments | Notes |
|----------------|---------|-----------|--------------|-------|
| **Upfront**    | 100%    | 0%        | 0            | Full payment now |
| **Installments** | 30%  | 5% of deposit | 12 months | Most common |
| **Cash**       | 0%      | 0%        | 0            | Pay at office later |

### Corporate Learners
| Payment Option | Deposit | Admin Fee | Installments | Notes |
|----------------|---------|-----------|--------------|-------|
| **Installments ONLY** | 30% | 5% of deposit | 12 months | Mandatory for corporate |

### Pricing by Role (Default)
```dart
PricingConstants.getLearnershipPrice(role: 'SOC Analyst')     // $12,000
PricingConstants.getLearnershipPrice(role: 'Cloud Engineer')  // $11,000
PricingConstants.getLearnershipPrice(role: 'Data Analyst')    // $10,000
```

---

## 📁 Key Files

### Frontend
```
frontend/lib/src/
├── presentation/
│   ├── pages/
│   │   └── learnerships/
│   │       ├── learnership_enrollment_page.dart          # Main browsing page
│   │       ├── learnership_complete_enrollment_page.dart # Alternative entry point
│   │       └── components/
│   │           ├── learnership_filters.dart
│   │           └── learnership_marquee.dart
│   │       └── providers/
│   │           └── learnership_data_provider.dart
│   │
│   ├── widgets/
│   │   ├── modals/
│   │   │   └── multi_step_learnership_enrollment_modal.dart  # Main enrollment flow
│   │   ├── enrollment/
│   │   │   ├── enrollment_type_selection.dart
│   │   │   ├── company_enrollment_form.dart
│   │   │   └── enrollment_form_widget.dart
│   │   ├── headers/
│   │   │   └── enrollment_page_header.dart
│   │   └── panels/
│   │       └── bulk_enrollment_panel.dart
│   │
│   └── pages/payment/
│       ├── payment_provider_selection_page.dart    # Payment gateway selection
│       ├── payment_result_page.dart                # Success/failure result
│       ├── eft_payment_result_page.dart
│       └── cash_payment_instructions_page.dart
│
└── core/
    ├── api/
    │   └── api_client.dart              # Payment API calls
    ├── config/
    │   ├── payment_config.dart          # Payment provider config
    │   └── african_banks.dart           # EFT bank list
    ├── constants/
    │   └── pricing_constants.dart       # Role-based pricing
    ├── services/
    │   ├── currency_service.dart        # Currency conversion
    │   └── auth_service.dart
    └── utils/
        ├── course_icons.dart
        └── african_phone_validator.dart
```

### Backend
```
backend/apps/
├── learnerships/
│   ├── models.py                       # LearnershipProgramme, LearnershipEnrollment
│   ├── serializers.py
│   ├── urls.py
│   ├── views/
│   │   └── learnership_views.py
│   └── migrations/
│       └── 0017_learnershipenrollment_db_alignment.py
│
├── payments/
│   ├── models.py                       # Order, PaymentReference, Enrollment
│   ├── serializers.py
│   ├── enrollment_serializers.py
│   ├── enrollment_views.py
│   ├── enrollment_urls.py
│   └── views/
│       └── learnership_payment_views.py  # Calculate & validate payment plans
│
└── notifications/
    └── templates/
        └── notifications/emails/
            ├── enrollment_success.html
            └── enrollment_failure.html
```

---

## 🔄 State Management

### LearnershipDataProvider
```dart
class LearnershipState {
  List<Learnership> learnerships;
  Map<String, List<String>> countries;
  Map<String, List<String>> cities;
  String? selectedSpecialization;
  String? selectedCountry;
  String? selectedCity;
  List<Learnership> enrollmentOpen;
  List<Learnership> upcoming;
  bool isLoading;
  String? error;
}
```

### MultiStepLearnershipEnrollmentModal State
```dart
class _MultiStepLearnershipEnrollmentModalState {
  int _currentStep = 0;
  bool _isCorporate = false;
  bool _isSubmitting = false;
  String _paymentOption = 'upfront';
  
  // Corporate data
  Map<String, dynamic>? _companyData;
  Map<String, dynamic>? _companyLocation;
  List<CorporateLearnerData> _corporateLearners = [];
  
  // Individual data
  LearnerFormData _individualLearnerData;
  List<EvidenceUploadData> _uploadedEvidence = [];
  
  String? _prefillEmail;
}
```

---

## 🎨 UI/UX Flow

### Individual Enrollment Flow
```
┌─────────────────┐
│ Browse Programs │
│ /learnerships   │
└────────┬────────┘
         │ Tap "Enroll"
         ▼
┌─────────────────────────┐
│ Step 0: Choose Type     │
│ ┌─────────────────────┐ │
│ │ ○ Individual        │ │
│ │ ○ Corporate         │ │
│ └─────────────────────┘ │
└────────┬────────────────┘
         │ Select Individual
         ▼
┌─────────────────────────┐
│ Step 1: Personal Info   │
│ - Name, Email, Phone    │
│ - DOB, ID Number        │
│ - Address, Location     │
│ - Education, Occupation │
│ - Emergency Contact     │
│ - Banking Details       │
│ [Pre-filled from profile]│
└────────┬────────────────┘
         │ Continue
         ▼
┌─────────────────────────┐
│ Step 2: Upload Evidence │
│ - Prerequisite 1 [📎]   │
│ - Prerequisite 2 [📎]   │
│ - Prerequisite 3 [📎]   │
│                         │
│ [File picker with       │
│  validation]            │
└────────┬────────────────┘
         │ Continue
         ▼
┌─────────────────────────┐
│ Step 3: Payment Option  │
│ ┌─────────────────────┐ │
│ │ ○ Upfront ($12,000) │ │
│ │ ○ Installments      │ │
│ │   ($3,780 now +     │ │
│ │    $700/mo)         │ │
│ │ ○ Cash (pay later)  │ │
│ └─────────────────────┘ │
│                         │
│ [Show payment breakdown]│
└────────┬────────────────┘
         │ Continue
         ▼
┌─────────────────────────┐
│ Step 4: Review & Submit │
│ - All data summary      │
│ - Terms checkbox ☐      │
│                         │
│ [Submit Button]         │
└────────┬────────────────┘
         │ Submit
         ▼
┌─────────────────────────┐
│ Payment Initiation      │
│ API Call                │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│ Payment Provider        │
│ Selection Dialog        │
│                         │
│ ┌─────────────────────┐ │
│ │ 💳 Card             │ │
│ │ 📱 Mobile Money     │ │
│ │ 🏦 EFT Transfer     │ │
│ │ 📷 QR Code          │ │
│ │ 💵 Cash             │ │
│ └─────────────────────┘ │
└────────┬────────────────┘
         │ Select & Pay
         ▼
┌─────────────────────────┐
│ Payment Processing      │
│ - Hosted checkout       │
│ - Status polling        │
│ - Success/Failure       │
└────────┬────────────────┘
         │ Success
         ▼
┌─────────────────────────┐
│ Enrollment Finalization │
│ API Call                │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│ ✅ Success Page         │
│ - Enrollment ID         │
│ - Provisional status    │
│ - Next steps email      │
└─────────────────────────┘
```

### Corporate Enrollment Flow
```
┌─────────────────┐
│ Browse Programs │
│ /learnerships   │
└────────┬────────┘
         │ Tap "Enroll"
         ▼
┌─────────────────────────┐
│ Step 0: Choose Type     │
│ ┌─────────────────────┐ │
│ │ ○ Individual        │ │
│ │ ● Corporate         │ │
│ └─────────────────────┘ │
└────────┬────────────────┘
         │ Select Corporate
         ▼
┌─────────────────────────┐
│ Step 1: Company Info    │
│ - Company Name          │
│ - Registration Number   │
│ - Contact Email/Phone   │
│ - Billing Address       │
│ - Number of Learners    │
│ - Location              │
└────────┬────────────────┘
         │ Continue
         ▼
┌─────────────────────────┐
│ Step 2: Add Learners    │
│ + Add Learner Button    │
│                         │
│ Learner 1:              │
│ [Name] [Email]        X │
│                         │
│ Learner 2:              │
│ [Name] [Email]        X │
│                         │
│ [Each learner gets      │
│  email invitation]      │
└────────┬────────────────┘
         │ Continue
         ▼
┌─────────────────────────┐
│ Step 3: Payment (Inst.) │
│ Installment Plan Only   │
│                         │
│ Deposit: 30% × N        │
│ Admin Fee: 5%           │
│ Total Due Now: $X,XXX   │
│                         │
│ [Show breakdown]        │
└────────┬────────────────┘
         │ Continue
         ▼
┌─────────────────────────┐
│ Step 4: Review & Submit │
│ - Company summary       │
│ - Learners list         │
│ - Terms checkbox ☐      │
│                         │
│ [Submit Button]         │
└────────┬────────────────┘
         │ Submit
         ▼
┌─────────────────────────┐
│ Payment Initiation      │
│ API Call                │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│ Payment Provider        │
│ Selection Dialog        │
└────────┬────────────────┘
         │ Select & Pay
         ▼
┌─────────────────────────┐
│ Payment Processing      │
└────────┬────────────────┘
         │ Success
         ▼
┌─────────────────────────┐
│ ✅ Success Page         │
│ - Company enrollment    │
│ - Email invitations sent│
│ - Learners complete     │
│   their own enrollment  │
└─────────────────────────┘
```

---

## 🔧 Payment Integration Points

### 1. Payment Calculation (Before Form Display)
**Location:** `multi_step_learnership_enrollment_modal.dart` - Step 3
**Purpose:** Calculate payment breakdown based on selected option
**API:** `/api/v1/payments/calculate-learnership-plan/`

```dart
Future<void> _calculatePaymentPlan() async {
  final response = await ApiClient.post(
    '/api/v1/payments/calculate-learnership-plan/',
    data: {
      'programme_id': widget.learnership.id,
      'payment_option': _paymentOption,
      'is_corporate': _isCorporate,
      'learner_count': _corporateLearners.length,
      'currency': CurrencyService.instance.userCurrency,
    },
  );
  
  setState(() {
    _paymentBreakdown = response['calculated_prices'];
  });
}
```

### 2. Payment Initiation (After Form Submission)
**Location:** `multi_step_learnership_enrollment_modal.dart` - Submit handler
**Purpose:** Create payment order and get reference
**API:** `/api/v1/payments/initiate/`

```dart
Future<void> _submitEnrollment() async {
  // 1. Validate form data
  // 2. Calculate total amount
  // 3. Initiate payment
  final response = await ApiClient.initiatePayment(
    programId: widget.learnership.id.toString(),
    type: 'learnership',
    amount: totalAmount,
    metadata: enrollmentData,
  );
  
  // 4. Navigate to payment selection
  PaymentProviderSelectionPage.show(
    context,
    reference: response['reference'],
    amount: totalAmount,
    // ... other params
  );
}
```

### 3. Payment Provider Selection
**Location:** `payment_provider_selection_page.dart`
**Purpose:** Let user choose payment method and complete payment
**Features:**
- Fetch available providers for country
- Display payment methods (card, mobile money, EFT, QR, cash)
- Hosted checkout widget
- Payment status polling
- Success/failure handling

### 4. Enrollment Finalization (After Payment Success)
**Location:** Backend - `/api/v1/payments/finalize-enrollment/`
**Purpose:** Create enrollment record after successful payment
**Actions:**
- Create LearnershipEnrollment record
- Link to Order and PaymentReference
- Set enrollment status (provisional/confirmed)
- Send notification emails
- For corporate: send email invitations to learners

---

## 🚨 Current Issues & Areas for Improvement

### 1. Payment Flow Gaps
- ❌ No payment calculation call before showing payment options
- ❌ Payment validation not integrated in form submission
- ❌ No error handling for payment failures during enrollment
- ❌ Missing retry mechanism for failed payments

### 2. State Management
- ⚠️ Payment breakdown not persisted across modal rebuilds
- ⚠️ No loading state during payment calculation
- ⚠️ Enrollment data lost if user closes modal during payment

### 3. User Experience
- ⚠️ No payment confirmation before redirect to gateway
- ⚠️ Missing payment receipt/invoice generation
- ⚠️ No payment history view for enrolled learners
- ⚠️ Corporate learners don't see payment status

### 4. Business Logic
- ✅ Corporate must use installments (enforced)
- ✅ Prerequisite evidence required (enforced)
- ⚠️ Payment plan changes not reflected after initial calculation
- ⚠️ Currency conversion not real-time

---

## 📋 Next Steps for Payment Flow Work

### Phase 1: Payment Calculation Integration
1. Add payment calculation API call in Step 3
2. Display dynamic payment breakdown
3. Handle calculation errors
4. Add loading states

### Phase 2: Payment Validation
1. Validate payment amount before submission
2. Check available slots before payment
3. Handle validation errors gracefully
4. Add retry logic

### Phase 3: Payment Processing
1. Improve payment provider selection UI
2. Add payment method icons
3. Implement hosted checkout properly
4. Add payment status polling
5. Handle payment timeouts

### Phase 4: Post-Payment Flow
1. Enrollment finalization on payment success
2. Send confirmation emails
3. Generate payment receipts
4. Add payment history view
5. Handle refunds/stipends

### Phase 5: Corporate Enhancements
1. Bulk payment calculation for multiple learners
2. Company payment dashboard
3. Learner payment tracking
4. Invoice generation for corporate

---

## 📊 Database Schema

### LearnershipProgramme
```python
class LearnershipProgramme(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    duration_months = models.IntegerField()
    cost_usd = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    prerequisites = models.JSONField(default=list)
    max_participants = models.IntegerField()
    current_participants = models.IntegerField(default=0)
    # ... other fields
```

### LearnershipEnrollment
```python
class LearnershipEnrollment(models.Model):
    programme = models.ForeignKey(LearnershipProgramme, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    enrollment_type = models.CharField(max_length=20)  # individual/company
    status = models.CharField(max_length=20)  # provisional/confirmed/rejected
    learner_data = models.JSONField()  # Personal info
    company_data = models.JSONField(null=True)  # If corporate
    evidence_documents = models.JSONField(default=list)
    payment_status = models.CharField(max_length=20)
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    # ... other fields
```

### Order (Payments App)
```python
class Order(models.Model):
    reference = models.CharField(max_length=100, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3)
    status = models.CharField(max_length=20)  # pending/paid/failed/refunded
    payment_references = models.ManyToManyField(PaymentReference)
    enrollment_type = models.CharField(max_length=20)
    enrollment_id = models.IntegerField(null=True)
    metadata = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    # ... other fields
```

---

## 🎯 Summary

The Learnership Enrollment flow is **well-structured** with:
- ✅ Clear separation between individual and corporate paths
- ✅ Multi-step form with validation
- ✅ Payment option selection (upfront/installments/cash)
- ✅ Integration with payment gateway via PaymentProviderSelectionPage
- ✅ Business rules enforcement (corporate installments, prerequisites)

**Ready for payment flow work** with clear integration points identified.

---

**Generated:** 2026-03-18
**Author:** Qwen Code
**Purpose:** Render enrollment flow for payment integration work
